"""The live replay against a stand-in for symphron and for the loaded model."""

import json
import sys
import types

import pytest

from local_models.capabilities.instruction_extraction import live_replay


def logged(capsys):
    """The stderr log records as text lines: the screen carries logs now, stdout stays empty."""
    out, err = capsys.readouterr()
    assert out == ""
    return "\n".join(json.loads(line).get("message", "") for line in err.splitlines())


def fake_symphron(tmp_path, answer_kind="task", store=True):
    def records(home, today):
        root = home / "records"
        return [{"name": p.name, "ledgers": p} for p in sorted(root.iterdir())]

    def propose(home, target, session, messages, transcript, deadline, stamp):
        if not store:
            return
        ledger = target["ledgers"] / "proposals.jsonl"
        with ledger.open("a") as out:
            out.write(json.dumps({"entry": {"answer": {"kind": answer_kind}}}) + "\n")

    payloads = []

    def payload(record, session, message, path):
        payloads.append((record["name"], message.message_id, path))

    judge = types.SimpleNamespace(propose=propose, _payload=payload)
    return types.SimpleNamespace(
        judge=judge,
        Message=lambda **fields: types.SimpleNamespace(**fields),
        criteria=lambda agent: {"control": [{"tool": "AskUserQuestion"}]},
        records=records,
        payloads=payloads,
    )


@pytest.fixture
def replay(home, transcripts, tmp_path, monkeypatch):
    fake = fake_symphron(tmp_path)
    monkeypatch.setattr(live_replay, "Symphron", lambda: fake)
    monkeypatch.setattr(live_replay, "TRANSCRIPTS", transcripts)
    monkeypatch.setattr(live_replay, "wait_loaded", lambda: 0.0)
    return fake


def base(home, tmp_path):
    return ["--home", str(home), "--out", str(tmp_path / "out"), "--timeout", "5"]


def test_check_builds_every_payload_without_a_model(replay, home, tmp_path, capsys):
    live_replay.main([*base(home, tmp_path), "--check"])
    text = logged(capsys)
    assert "check ok: every payload builds" in text and "slices: 1 with a transcript" in text
    # The words ledger holds m1 twice; the replay keeps both, as symphron would see them.
    assert [p[1] for p in replay.payloads] == ["m1", "m2", "m3", "m1"]
    assert "[judge]" in next((tmp_path / "out").glob("*/home/config.toml")).read_text()


def test_replay_stores_one_proposal_per_message(replay, home, tmp_path, capsys):
    live_replay.main([*base(home, tmp_path), "--limit", "2"])
    text = logged(capsys)
    assert "kinds: {'task': 2}" in text
    seconds = next((tmp_path / "out").glob("*/seconds.jsonl"))
    rows = [json.loads(line) for line in seconds.read_text().splitlines()]
    assert [r["kind"] for r in rows] == ["task", "task"]
    live_replay.main([*base(home, tmp_path), "--same-as", str(seconds)])
    assert "3 messages" in logged(capsys)
    # A later run the same day keeps its own ledger and summary.
    second = next((tmp_path / "out").glob("*/seconds-2.jsonl"))
    rows = [json.loads(line) for line in second.read_text().splitlines()]
    assert [r["message_id"] for r in rows] == ["m1", "m2", "m1"]
    assert [r["message_id"] for r in map(json.loads, seconds.read_text().splitlines())] == [
        "m1",
        "m2",
    ]
    missing = tmp_path / "missing.jsonl"
    missing.write_text(json.dumps({"message_id": "x"}) + "\n\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="names 1 messages, 0 found"):
        live_replay.main([*base(home, tmp_path), "--same-as", str(missing)])


def test_a_refused_append_stops_the_replay(home, transcripts, tmp_path, monkeypatch):
    monkeypatch.setattr(live_replay, "Symphron", lambda: fake_symphron(tmp_path, store=False))
    monkeypatch.setattr(live_replay, "TRANSCRIPTS", transcripts)
    monkeypatch.setattr(live_replay, "wait_loaded", lambda: 0.0)
    with pytest.raises(SystemExit, match="no proposal stored"):
        live_replay.main(base(home, tmp_path))


def test_three_early_abstentions_stop_the_replay(home, transcripts, tmp_path, monkeypatch):
    fake = fake_symphron(tmp_path, answer_kind="ambiguous")
    monkeypatch.setattr(live_replay, "Symphron", lambda: fake)
    monkeypatch.setattr(live_replay, "TRANSCRIPTS", transcripts)
    monkeypatch.setattr(live_replay, "wait_loaded", lambda: 0.0)
    with pytest.raises(SystemExit, match="first three abstained"):
        live_replay.main(base(home, tmp_path))


def test_an_empty_home_is_refused(tmp_path, monkeypatch):
    empty = tmp_path / "empty"
    (empty / "records").mkdir(parents=True)
    (empty / "config.toml").write_text("", encoding="utf-8")
    monkeypatch.setattr(live_replay, "Symphron", lambda: fake_symphron(tmp_path))
    with pytest.raises(SystemExit, match="no own messages"):
        live_replay.main(["--home", str(empty), "--out", str(tmp_path / "o")])


def test_check_deletes_nothing_and_each_run_gets_its_own_home(replay, home, tmp_path, capsys):
    live_replay.main([*base(home, tmp_path), "--limit", "1"])
    day = next((tmp_path / "out").iterdir())
    first = day / "home"
    proposals = first / "records" / "demo" / "proposals.jsonl"
    stored = proposals.read_text()
    assert stored and (first / live_replay.MARKER).is_file()
    live_replay.main([*base(home, tmp_path), "--check"])
    assert proposals.read_text() == stored
    assert (day / "home-2" / "config.toml").is_file()


def test_a_target_without_the_marker_is_not_deleted(tmp_path):
    source = tmp_path / "source"
    (source / "records").mkdir(parents=True)
    (source / "config.toml").write_text("", encoding="utf-8")
    target = tmp_path / "target"
    target.mkdir()
    keep = target / "precious.txt"
    keep.write_text("keep")
    with pytest.raises(SystemExit, match="refusing to delete"):
        live_replay.scratch_home(source, target, "judge.py", 5)
    assert keep.read_text() == "keep"


def test_scratch_home_ignores_stray_files_and_strips_judge_subtables(tmp_path):
    source = tmp_path / "source"
    (source / "records" / "demo").mkdir(parents=True)
    (source / "records" / ".DS_Store").write_bytes(b"junk")
    (source / "records" / "demo" / ".DS_Store").write_bytes(b"junk")
    (source / "config.toml").write_text(
        '[other]\nkeep = 1\n\n[judge] # local\ncommand = "stale-judge"\n\n[judge.env]\nX = "1"\n',
        encoding="utf-8",
    )
    target = tmp_path / "target"
    live_replay.scratch_home(source, target, "judge.py", 5)
    config = (target / "config.toml").read_text()
    assert config == (
        "[other]\nkeep = 1\n\n\n[judge]\n"
        f'command = "{sys.executable}"\n'
        'args = ["judge.py", "--timeout", "5"]\n'
        "timeout_seconds = 5\n"
    )
    assert sorted(str(p.relative_to(target)) for p in target.rglob("*")) == [
        ".live-replay-home",
        "config.toml",
        "records",
        "records/demo",
    ]


def test_bad_limit_and_timeout_are_refused(home, tmp_path, monkeypatch):
    monkeypatch.setattr(live_replay, "Symphron", lambda: fake_symphron(tmp_path))
    with pytest.raises(SystemExit, match="2"):
        live_replay.main([*base(home, tmp_path), "--limit", "0"])
    with pytest.raises(SystemExit, match="2"):
        live_replay.main([*base(home, tmp_path), "--limit", "-1"])
    with pytest.raises(SystemExit, match="2"):
        live_replay.main(["--home", str(home), "--out", str(tmp_path / "out"), "--timeout", "0"])


def test_p90_is_the_nearest_rank_value():
    assert live_replay.p90([5.0]) == 5.0
    assert live_replay.p90([2.0, 60.0]) == 60.0
    assert live_replay.p90([1.0, 2.0, 3.0, 4.0, 5.0]) == 5.0
    assert live_replay.p90([float(i) for i in range(1, 11)]) == 9.0


def test_wait_loaded_waits_for_the_model_then_loads(monkeypatch):
    states = iter([live_replay.NotReady("loading"), None])

    def ready(url, model):
        state = next(states)
        if state:
            raise state

    class Answer:
        def read(self):
            return b"{}"

    monkeypatch.setattr(live_replay, "ready", ready)
    monkeypatch.setattr(live_replay.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(live_replay.urllib.request, "urlopen", lambda request, timeout: Answer())
    assert live_replay.wait_loaded() >= 0


def test_wait_loaded_gives_up(monkeypatch):
    def never(url, model):
        raise live_replay.NotReady("other model")

    clock = iter([0, 0, 500])
    monkeypatch.setattr(live_replay, "ready", never)
    monkeypatch.setattr(live_replay.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(live_replay.time, "monotonic", lambda: next(clock))
    with pytest.raises(SystemExit, match="model not loaded"):
        live_replay.wait_loaded()


def test_symphron_modules_come_from_its_source(tmp_path, monkeypatch):
    package = tmp_path / "symphron"
    for name in ("delivery", "extraction", "record"):
        (package / name).mkdir(parents=True)
    (package / "__init__.py").write_text("")
    (package / "delivery" / "__init__.py").write_text("")
    (package / "delivery" / "judge.py").write_text("")
    (package / "extraction" / "__init__.py").write_text("Message = object\n")
    (package / "extraction" / "extraction.py").write_text("def _criteria(agent):\n    return {}\n")
    (package / "record" / "__init__.py").write_text("def records(home, today):\n    return []\n")
    monkeypatch.setattr(live_replay.sys, "path", list(live_replay.sys.path))
    for name in list(live_replay.sys.modules):
        if name == "symphron" or name.startswith("symphron."):
            monkeypatch.delitem(live_replay.sys.modules, name)
    found = live_replay.Symphron(str(tmp_path))
    assert found.Message is object and found.records(None, None) == []
