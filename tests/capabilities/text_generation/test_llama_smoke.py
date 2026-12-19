"""llama_smoke: package files, server command, the chat request, a whole run and the watchdog."""

import hashlib
import json
import os
import signal
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from local_models import cli
from local_models.capabilities.text_generation.scripts import (
    answer_score,
    llama_longctx,
    llama_reasoning,
    llama_smoke,
)
from local_models.core import catalog, host

FAKE_SERVER = """
import argparse, json, os, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

if "--version" in sys.argv:
    print("version: fake (build 1)")
    raise SystemExit(0)

parser = argparse.ArgumentParser()
parser.add_argument("-m")
parser.add_argument("--mmproj")
parser.add_argument("--host", default="127.0.0.1")
parser.add_argument("--port", type=int, required=True)
args, _ = parser.parse_known_args()
mode = os.environ.get("FAKE_MODE", "")
if os.environ.get("FAKE_PIDFILE"):
    with open(os.environ["FAKE_PIDFILE"], "w") as fh:
        fh.write(str(os.getpid()))

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass
    def reply(self, code, payload):
        data = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path == "/health":
            if self.server.ready:
                self.reply(200, {"status": "ok"})
            else:
                self.reply(503, {"error": "loading"})
        elif self.path == "/props":
            if mode == "bad-props":
                data = b"<html>not a llama server</html>"
                self.send_response(200)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            else:
                self.reply(200, {"model_path": self.server.model_path})
    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        if mode == "fail-posts":
            self.reply(500, {"error": "boom"})
            return
        self.reply(200, {
            "choices": [{"message": {"content": "fake answer"}}],
            "timings": {"prompt_n": 10, "predicted_n": 3,
                        "prompt_per_second": 100.0, "predicted_per_second": 20.0},
            "usage": {"prompt_tokens": 10, "completion_tokens": 3},
        })

server = ThreadingHTTPServer((args.host, args.port), Handler)
server.ready = False
server.model_path = "/other/model.gguf" if mode == "foreign" else args.m

def become_ready():
    if mode == "never-ready":
        return
    time.sleep(0.3)
    server.ready = True

threading.Thread(target=become_ready, daemon=True).start()
server.serve_forever()
"""


def write_script(path: Path, text: str) -> Path:
    path.write_text(text)
    path.chmod(0o755)
    return path


def fake_environment(tmp_path, monkeypatch, mode="", exits=0):
    """A fake llama-server wrapper, package files, catalog and evidence path in tmp_path."""
    out = tmp_path / "evidence"
    wrapper = tmp_path / "llama-server"
    if exits:
        write_script(wrapper, f"#!/bin/sh\nexit {exits}\n")
    else:
        server = write_script(tmp_path / "fake_server.py", FAKE_SERVER)
        write_script(wrapper, f'#!/bin/sh\nexec "{sys.executable}" "{server}" "$@"\n')
    package = tmp_path / "models" / "pkg"
    package.mkdir(parents=True)
    (package / "M-Q4.gguf").write_bytes(b"not a real model")
    (package / "mmproj-M.gguf").write_bytes(b"not a real projector")
    model = catalog.Model("m", "M-Q4", "llama-cpp", "hf:x/y", "r1", "MIT", "pkg")
    runtime = catalog.Runtime("llama-cpp", "command", str(wrapper))
    monkeypatch.setattr(
        llama_smoke.catalog,
        "load",
        lambda: catalog.Catalog({}, {"m": model}, {"llama-cpp": runtime}, {}, {}),
    )
    monkeypatch.setattr(llama_smoke.paths, "models", lambda name: str(tmp_path / "models"))
    monkeypatch.setattr(llama_smoke, "OUT", out)
    monkeypatch.setattr(llama_smoke, "IMAGE", tmp_path / "missing.png")
    # The test must not depend on this host's memory readings.
    monkeypatch.setattr(llama_smoke, "swap_used_mib", lambda: 100.0)
    monkeypatch.setattr(llama_smoke, "pressure_level", lambda: 1)
    monkeypatch.setattr(llama_smoke, "available_mib", lambda: 10.0 * 2**20)
    monkeypatch.setenv("FAKE_MODE", mode)
    monkeypatch.setenv("FAKE_PIDFILE", str(tmp_path / "server.pid"))
    return out


def one_report(out: Path) -> dict:
    reports = list(out.glob("llama-smoke-m-*.json"))
    assert len(reports) == 1
    return json.loads(reports[0].read_text())


def test_pick_files_takes_the_first_shard_and_the_projector(tmp_path):
    for name in (
        "M-00002-of-00003.gguf",
        "M-00001-of-00003.gguf",
        "M-00003-of-00003.gguf",
        "mmproj-M-BF16.gguf",
        "README.md",
    ):
        (tmp_path / name).write_bytes(b"")
    main, mmproj = llama_smoke.pick_files(tmp_path, "M")
    assert main.name == "M-00001-of-00003.gguf"
    assert mmproj.name == "mmproj-M-BF16.gguf"


def test_pick_files_reports_missing_files_as_none(tmp_path):
    assert llama_smoke.pick_files(tmp_path, "M") == (None, None)


def test_server_command_sets_context_layers_port_and_projector():
    command = llama_smoke.server_command(
        "/b/llama-server", Path("/w/m.gguf"), Path("/w/mm.gguf"), 8081, 8192
    )
    assert command[0] == "/b/llama-server"
    assert command[command.index("-m") + 1] == "/w/m.gguf"
    assert command[command.index("-c") + 1] == "8192"
    assert command[command.index("-ngl") + 1] == "99"
    assert command[command.index("--port") + 1] == "8081"
    assert command[-2:] == ["--mmproj", "/w/mm.gguf"]
    plain = llama_smoke.server_command("/b/llama-server", Path("/w/m.gguf"), None, 8081, 8192)
    assert plain == command[:-2]


def test_ask_posts_a_chat_completion_with_the_thinking_flag_and_the_image():
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append((self.path, body))
            data = json.dumps({"choices": [{"message": {"content": "ok"}}]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{server.server_address[1]}"
        data, wall = llama_smoke.ask(base, "M-Q4", "hello", None, True)
        assert data["choices"][0]["message"]["content"] == "ok"
        assert wall >= 0
        _, body = seen[0]
        assert seen[0][0] == "/v1/chat/completions"
        assert body["model"] == "M-Q4" and body["messages"][0]["content"] == "hello"
        assert body["chat_template_kwargs"] == {"enable_thinking": True}
        assert body["cache_prompt"] is False
        llama_smoke.ask(base, "M-Q4", "look", "QUJD", False)
        body = seen[1][1]
        content = body["messages"][0]["content"]
        assert content[0] == {"type": "text", "text": "look"}
        assert content[1]["image_url"]["url"] == "data:image/png;base64,QUJD"
        assert body["chat_template_kwargs"] == {"enable_thinking": False}
        # A template argument set is sent whole, whatever `think` says.
        pair = {"enable_thinking": False, "reasoning_effort": "off"}
        llama_smoke.ask(base, "M-Q4", "x", None, True, template=pair)
        assert seen[2][1]["chat_template_kwargs"] == pair
    finally:
        server.shutdown()
        server.server_close()


def test_rate_formats_numbers_and_unknown():
    assert llama_smoke.rate(12.34) == "12.3"
    assert llama_smoke.rate(3) == "3.0"
    assert llama_smoke.rate(None) == "?"


def test_rss_bytes_reads_a_live_process_and_none_for_a_finished_one():
    assert llama_smoke.rss_bytes(os.getpid()) > 0
    done = subprocess.Popen([sys.executable, "-c", "pass"])
    done.wait()
    assert llama_smoke.rss_bytes(done.pid) is None


def test_memory_stop_reason_names_the_line_that_fired():
    assert host.memory_stop_reason(None, 1) == "swap-unreadable"
    assert host.memory_stop_reason(host.SWAP_STOP_MIB, 1) == "swap"
    assert host.memory_stop_reason(100.0, 2) == "pressure"
    assert host.memory_stop_reason(100.0, 1) == ""
    assert host.memory_stop_reason(100.0, None) == ""


def test_llama_smoke_is_declared_heavy():
    assert cli.evaluations_of("text-generation")["llama-smoke"].heavy


def test_a_signal_turns_into_a_nonzero_exit():
    with pytest.raises(SystemExit) as stopped:
        llama_smoke.exit_on_signal(signal.SIGTERM, None)
    assert stopped.value.code == 128 + signal.SIGTERM


def test_a_run_writes_rows_and_report_then_stops_the_server(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch)
    image = tmp_path / "pic.png"
    image.write_bytes(b"png bytes")
    monkeypatch.setattr(llama_smoke, "IMAGE", image)
    assert llama_smoke.main(["m"]) == 0
    record = one_report(out)
    assert record["model"] == "m" and record["revision"] == "r1" and record["licence"] == "MIT"
    assert record["server_version"] == "version: fake (build 1)"
    assert record["command"][0].endswith("llama-server")
    assert record["command"][-2:] == ["--mmproj", str(tmp_path / "models/pkg/mmproj-M.gguf")]
    assert record["load_seconds"] is not None
    assert [case["name"] for case in record["cases"]] == ["zh-short", "math", "code", "vision"]
    assert [case["think"] for case in record["cases"]] == [False, True, False, False]
    assert record["cases"][0]["generated_tokens"] == 3
    assert record["cases"][0]["generated_per_second"] == 20.0
    assert record["cases"][0]["reasoning_chars"] == 0
    assert record["image_sha256"] == hashlib.sha256(b"png bytes").hexdigest()
    assert record["peak_rss_bytes"] > 0
    assert record["kill_reason"] == "" and record["exit"] is None
    rows = list(out.glob("llama-smoke-m-*.rows.jsonl"))
    assert len(rows) == 1
    assert [json.loads(line) for line in rows[0].read_text().splitlines()] == record["cases"]
    pid = int((tmp_path / "server.pid").read_text())
    with pytest.raises(ProcessLookupError):
        os.killpg(pid, 0)


def test_a_missing_image_skips_the_vision_case(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch)
    assert llama_smoke.main(["m"]) == 0
    record = one_report(out)
    assert [case["name"] for case in record["cases"]] == ["zh-short", "math", "code", "vision"]
    assert record["cases"][3] == {
        "name": "vision",
        "skipped": f"{tmp_path / 'missing.png'} not found",
    }


def test_a_package_without_a_projector_skips_the_vision_case(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch)
    (tmp_path / "models/pkg/mmproj-M.gguf").unlink()
    image = tmp_path / "pic.png"
    image.write_bytes(b"png")
    monkeypatch.setattr(llama_smoke, "IMAGE", image)
    assert llama_smoke.main(["m"]) == 0
    assert one_report(out)["cases"][3] == {"name": "vision", "skipped": "no mmproj"}


@pytest.mark.parametrize(
    ("used", "level", "reason"),
    [
        (host.SWAP_STOP_MIB + 1, 1, "swap"),
        (100.0, 2, "pressure"),
        (None, 1, "swap-unreadable"),
    ],
)
def test_the_watchdog_stops_the_server_at_the_memory_stop_line(
    tmp_path, monkeypatch, used, level, reason
):
    out = fake_environment(tmp_path, monkeypatch)
    monkeypatch.setattr(llama_smoke, "swap_used_mib", lambda: used)
    monkeypatch.setattr(llama_smoke, "pressure_level", lambda: level)
    with pytest.raises(SystemExit, match=f"server not ready: {reason}"):
        llama_smoke.main(["m"])
    record = one_report(out)
    assert record["kill_reason"] == reason and record["cases"] == []


def test_a_package_that_does_not_fit_in_free_memory_is_not_started(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch)
    package = tmp_path / "models" / "pkg"
    # Another quantisation in the package directory is not loaded, so it is not counted.
    (package / "Other-Q8.gguf").write_bytes(b"x" * 2**20)
    loaded_mib = 36 / 2**20  # the two files the server loads, 16 and 20 bytes
    monkeypatch.setattr(llama_smoke, "available_mib", lambda: 8191.0)
    with pytest.raises(SystemExit, match="server not ready: headroom: needs 8,192 MiB, 8,191"):
        llama_smoke.main(["m"])
    record = one_report(out)
    assert record["cases"] == [] and record["exit"] is None
    assert not (tmp_path / "server.pid").exists()
    target = llama_smoke.resolve("m")
    readings = {
        8192.0 + loaded_mib: "",  # the margin and the loaded files exactly
        8192.0 + loaded_mib / 2: "headroom: needs 8,192 MiB, 8,192 MiB available",
        None: "memory-unreadable",
    }
    reasons = {}
    for reading in readings:
        monkeypatch.setattr(llama_smoke, "available_mib", lambda reading=reading: reading)
        reasons[reading] = llama_smoke.headroom_reason(target)
    assert reasons == readings


def test_a_server_never_ready_is_stopped_at_the_load_timeout(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch, mode="never-ready")
    monkeypatch.setattr(llama_smoke, "LOAD_TIMEOUT", 0)
    with pytest.raises(SystemExit, match="server not ready: load-timeout"):
        llama_smoke.main(["m"])
    record = one_report(out)
    assert record["kill_reason"] == "load-timeout" and record["cases"] == []


def test_a_server_that_exits_is_not_ready(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch, exits=3)
    with pytest.raises(SystemExit, match="server not ready: exited 3"):
        llama_smoke.main(["m"])
    record = one_report(out)
    assert record["exit"] == 3 and record["cases"] == []


@pytest.mark.parametrize("mode", ["foreign", "bad-props"])
def test_a_different_server_on_the_port_is_not_measured(tmp_path, monkeypatch, mode):
    out = fake_environment(tmp_path, monkeypatch, mode=mode)
    monkeypatch.setattr(llama_smoke, "LOAD_TIMEOUT", 1)
    with pytest.raises(SystemExit, match="server not ready: load-timeout"):
        llama_smoke.main(["m"])
    assert one_report(out)["cases"] == []


def test_when_every_case_errors_it_exits_nonzero_with_rows_kept(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch, mode="fail-posts")
    with pytest.raises(SystemExit, match="every case failed"):
        llama_smoke.main(["m"])
    record = one_report(out)
    errors = [case for case in record["cases"] if "error" in case]
    assert [case["name"] for case in errors] == ["zh-short", "math", "code"]
    assert record["cases"][3] == {
        "name": "vision",
        "skipped": f"{tmp_path / 'missing.png'} not found",
    }


def test_sources_hash_each_named_script(tmp_path):
    script = tmp_path / "one.py"
    script.write_bytes(b"print(1)\n")
    assert llama_smoke.sources(str(script)) == {"one.py": hashlib.sha256(b"print(1)\n").hexdigest()}


def test_the_three_deeper_evaluations_are_declared_heavy():
    declared = cli.evaluations_of("text-generation")
    for name in ("llama-long-context", "llama-reasoning", "answer-score"):
        assert declared[name].heavy


def test_the_scripts_share_one_harness_and_one_rubric_module():
    assert (
        llama_reasoning.harness is llama_longctx.harness
        and answer_score.harness is llama_longctx.harness
    )
    assert llama_reasoning.answer_rubric is answer_score.answer_rubric
