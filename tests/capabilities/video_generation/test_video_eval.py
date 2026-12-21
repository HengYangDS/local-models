"""video_eval: stop reasons, process-group cleanup and rows that survive a failed clip."""

import json
import os
import signal
import subprocess
import sys
import threading
import time

import pytest

from local_models.capabilities.video_generation.scripts import video_eval


def row(**overrides):
    base = {
        "killed_for_swap": False,
        "kill_reason": "",
        "exit": 0,
        "swap_used_mib_after": 100.0,
    }
    return {**base, **overrides}


def test_stop_reason_names_the_condition_that_fired():
    assert video_eval.stop_reason(row()) is None
    assert video_eval.stop_reason(row(killed_for_swap=True, kill_reason="pressure")) == "pressure"
    assert video_eval.stop_reason(row(killed_for_swap=True, kill_reason="swap-unreadable")) == (
        "swap-unreadable"
    )
    assert video_eval.stop_reason(row(killed_for_swap=True, kill_reason="")) == "killed"
    assert video_eval.stop_reason(row(exit=1)) == "exit"
    assert video_eval.stop_reason(row(swap_used_mib_after=None)) == "swap-unreadable"
    assert video_eval.stop_reason(row(swap_used_mib_after=video_eval.SWAP_STOP_MIB + 1)) == "swap"


def alive(pid):
    try:
        os.killpg(pid, 0)
    except ProcessLookupError:
        return False
    return True


def test_stop_group_terminates_the_whole_group():
    child = subprocess.Popen(
        [sys.executable, "-c", "import time; time.sleep(60)"], start_new_session=True
    )
    assert alive(child.pid)
    video_eval.stop_group(child)
    assert child.poll() == -signal.SIGTERM and alive(child.pid) is False


def test_stop_group_escalates_to_sigkill():
    script = "import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(60)"
    child = subprocess.Popen([sys.executable, "-c", script], start_new_session=True)
    time.sleep(0.3)
    video_eval.stop_group(child, grace=0.2)
    assert child.poll() == -signal.SIGKILL and alive(child.pid) is False


def wait_gone(pid, seconds=2.0):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        time.sleep(0.02)
    return False


def test_stop_group_kills_a_grandchild_that_ignores_sigterm(tmp_path):
    ready, pid_file = tmp_path / "ready", tmp_path / "grandchild.pid"
    grandchild = (
        "import signal, sys, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); "
        "open(sys.argv[1], 'w').write('ready'); time.sleep(60)"
    )
    child_code = (
        "import os, subprocess, sys, time\n"
        "p = subprocess.Popen([sys.executable, '-c', sys.argv[1], sys.argv[2]])\n"
        "open(sys.argv[3], 'w').write(str(p.pid))\n"
        "while not os.path.exists(sys.argv[2]): time.sleep(0.02)\n"
        "time.sleep(60)\n"
    )
    child = subprocess.Popen(
        [sys.executable, "-c", child_code, grandchild, str(ready), str(pid_file)],
        start_new_session=True,
    )
    deadline = time.monotonic() + 5
    while not (ready.exists() and pid_file.exists()) and time.monotonic() < deadline:
        time.sleep(0.02)
    grandchild_pid = int(pid_file.read_text())
    video_eval.stop_group(child, grace=0.3)
    assert child.poll() is not None and wait_gone(grandchild_pid)


class FakeChild:
    pid = 2**30

    def __init__(self, code):
        self.code = code

    def poll(self):
        return self.code

    def wait(self, timeout=None):
        return self.code


def fake_popen(child, monkeypatch):
    monkeypatch.setattr(video_eval.subprocess, "Popen", lambda *a, **k: child)
    monkeypatch.setattr(video_eval, "swap_used_mib", lambda: 100.0)
    monkeypatch.setattr(video_eval, "pressure_level", lambda: 0)


def test_a_failed_clip_removes_a_stale_mp4_and_records_no_memory(monkeypatch, tmp_path):
    monkeypatch.setattr(video_eval, "OUT", str(tmp_path))
    stale = tmp_path / "ocean.mp4"
    stale.write_bytes(b"old clip")
    fake_popen(FakeChild(1), monkeypatch)
    got = video_eval.run_clip(video_eval.RUNS[0], 97, "2.3")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["ocean.log"]
    assert got["path"] is None and got["exit"] == 1
    assert got["peak_footprint_gb"] is None and got["max_rss_gb"] is None


class WatchChild:
    pid = 2**30

    def __init__(self):
        self.done = threading.Event()

    def poll(self):
        return -15 if self.done.is_set() else None

    def wait(self, timeout=None):
        self.done.wait(2)
        return -15


def watchdog_clip(monkeypatch, tmp_path, used):
    monkeypatch.setattr(video_eval, "OUT", str(tmp_path))
    monkeypatch.setattr(video_eval, "swap_used_mib", lambda: used)
    monkeypatch.setattr(video_eval, "pressure_level", lambda: 0)
    child = WatchChild()
    killed = []

    def killpg(pid, sig):
        if sig == 0:
            if child.done.is_set():
                raise ProcessLookupError
            return
        killed.append((pid, sig))
        child.done.set()

    monkeypatch.setattr(video_eval.os, "killpg", killpg)
    fake_popen(child, monkeypatch)
    monkeypatch.setattr(video_eval, "swap_used_mib", lambda: used)
    got = video_eval.run_clip(video_eval.RUNS[0], 97, "2.3")
    return got, killed


def test_the_watchdog_kills_a_child_that_ignores_sigterm(monkeypatch, tmp_path):
    class StubbornChild:
        pid = 2**30

        def __init__(self):
            self.signals = []
            self.dead = threading.Event()

        def poll(self):
            return -9 if self.dead.is_set() else None

        def wait(self, timeout=None):
            if not self.dead.wait(timeout if timeout is not None else 5):
                raise subprocess.TimeoutExpired(self.pid, timeout)
            return -9

    child = StubbornChild()

    def killpg(pid, sig):
        child.signals.append(sig)
        if sig == signal.SIGKILL:
            child.dead.set()
        elif sig == 0 and child.dead.is_set():
            raise ProcessLookupError

    monkeypatch.setattr(video_eval, "OUT", str(tmp_path))
    monkeypatch.setattr(video_eval, "pressure_level", lambda: 0)
    monkeypatch.setattr(video_eval.os, "killpg", killpg)
    fake_popen(child, monkeypatch)
    monkeypatch.setattr(video_eval, "swap_used_mib", lambda: video_eval.SWAP_STOP_MIB + 1)
    real = video_eval.stop_group
    monkeypatch.setattr(video_eval, "stop_group", lambda c, grace=0.2: real(c, grace=grace))
    got = video_eval.run_clip(video_eval.RUNS[0], 97, "2.3")
    assert child.signals[0] == signal.SIGTERM and signal.SIGKILL in child.signals
    assert got["killed_for_swap"] and got["kill_reason"] == "swap"


def test_the_watchdog_kill_reason_distinguishes_swap_and_unreadable(monkeypatch, tmp_path):
    got, killed = watchdog_clip(monkeypatch, tmp_path, None)
    assert killed[0] == (2**30, signal.SIGTERM)
    assert got["killed_for_swap"] and got["kill_reason"] == "swap-unreadable"
    got, killed = watchdog_clip(monkeypatch, tmp_path, video_eval.SWAP_STOP_MIB + 1)
    assert killed[0] == (2**30, signal.SIGTERM)
    assert got["killed_for_swap"] and got["kill_reason"] == "swap"


def test_generate_keeps_rows_of_finished_clips_when_the_next_fails(monkeypatch, tmp_path, capsys):
    weights = tmp_path / "weights"
    weights.mkdir()
    (weights / "manifest.json").write_text(
        json.dumps(
            {"ltx-2.3-mlx-q8": {"revision": "r1"}, "gemma-3-12b-it-4bit": {"revision": "g1"}}
        )
    )
    monkeypatch.setattr(video_eval, "OUT", str(tmp_path / "out"))
    monkeypatch.setattr(video_eval, "WEIGHTS", str(weights))
    monkeypatch.setattr(video_eval, "ROOT", str(tmp_path))
    monkeypatch.setattr(video_eval, "swap_used_mib", lambda: 100.0)
    calls = []

    def clip(run, frames, pack, image, mode, low_ram):
        calls.append(run["name"])
        if len(calls) == 2:
            raise RuntimeError("gpu exploded")
        return {
            "name": run["name"],
            "exit": 0,
            "path": None,
            "killed_for_swap": False,
            "kill_reason": "",
        }

    monkeypatch.setattr(video_eval, "run_clip", clip)
    with pytest.raises(RuntimeError, match="gpu exploded"):
        video_eval.generate(97, None, "2.3")
    rows = list((tmp_path / "out").glob("gen-*.rows.jsonl"))
    saved = [json.loads(line) for line in rows[0].read_text().splitlines()]
    assert [r["name"] for r in saved] == [video_eval.RUNS[0]["name"]]


def test_generate_reports_the_post_clip_swap_reason_and_stops(monkeypatch, tmp_path, capsys):
    weights = tmp_path / "weights"
    weights.mkdir()
    (weights / "manifest.json").write_text(
        json.dumps(
            {"ltx-2.3-mlx-q8": {"revision": "r1"}, "gemma-3-12b-it-4bit": {"revision": "g1"}}
        )
    )
    monkeypatch.setattr(video_eval, "OUT", str(tmp_path / "out"))
    monkeypatch.setattr(video_eval, "WEIGHTS", str(weights))
    monkeypatch.setattr(video_eval, "ROOT", str(tmp_path))
    monkeypatch.setattr(video_eval, "swap_used_mib", lambda: None)
    seen = []

    def clip(run, frames, pack, image, mode, low_ram):
        seen.append(run["name"])
        return {
            "name": run["name"],
            "exit": 0,
            "path": None,
            "killed_for_swap": False,
            "kill_reason": "",
        }

    monkeypatch.setattr(video_eval, "run_clip", clip)
    video_eval.generate(97, None, "2.3")
    out, err = capsys.readouterr()
    assert out == "" and len(seen) == 1
    assert any(
        json.loads(line).get("event") == "stopped"
        and json.loads(line).get("reason") == "swap-unreadable"
        for line in err.splitlines()
    )
    report = json.loads(next((tmp_path / "out").glob("gen-*.json")).read_text())
    assert len(report["rows"]) == 1


def test_generate_refuses_unknown_run_and_bad_frames(monkeypatch, tmp_path):
    monkeypatch.setattr(video_eval, "OUT", str(tmp_path))
    with pytest.raises(SystemExit, match="unknown run"):
        video_eval.generate(97, "nope", "2.3")
    with pytest.raises(SystemExit, match="--frames"):
        video_eval.generate(0, None, "2.3")
