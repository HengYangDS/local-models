"""Target parsing and fake-server runs of answer-score for Ollama and llama.cpp targets."""

import base64
import hashlib

import pytest

from local_models.capabilities.text_generation.scripts import (
    answer_score,
    llama_longctx,
)
from local_models.core import catalog, host

harness = llama_longctx.harness


def test_parse_target_accepts_ollama_and_llama_only():
    assert answer_score.parse_target("ollama:qwen") == ("ollama", "qwen")
    assert answer_score.parse_target("llama:qwen") == ("llama", "qwen")
    for bad in ("qwen", "ollama:", "hf:qwen", ":qwen"):
        with pytest.raises(SystemExit, match="expected ollama"):
            answer_score.parse_target(bad)


def test_total_score_sums_scored_rows_and_ignores_skipped_ones():
    rows = [
        {"score": {"passed": 2, "total": 2}},
        {"skipped": "no image"},
        {"score": {"passed": 1, "total": 6}},
    ]
    assert answer_score.total_score(rows) == {"passed": 3, "total": 8}


def test_answer_score_runs_ollama_then_llama_with_the_same_requests(
    tmp_path, monkeypatch, fake_environment, fake_ollama, one_report
):
    out = fake_environment()
    image = tmp_path / "pic.png"
    image.write_bytes(b"png bytes")
    monkeypatch.setattr(harness, "IMAGE", image)
    ollama = fake_ollama()
    monkeypatch.setattr(answer_score, "OLLAMA", ollama.url)
    try:
        assert answer_score.main(["ollama:o", "llama:m"]) == 0
    finally:
        ollama.close()
    record = one_report(out, "answer-score")
    assert record["context"] == 8192 and record["max_tokens"] == 2048
    assert record["temperature"] == 0.7 and record["top_p"] == 0.8
    assert record["image_sha256"] == hashlib.sha256(b"png bytes").hexdigest()
    assert set(record["sources"]) == {"answer_score.py", "llama_smoke.py", "answer_rubric.py"}
    first, second = record["targets"]
    assert first["kind"] == "ollama" and first["name"] == "o"
    assert first["model_id"] == "O-Q4" and first["digest"] == "sha256:abc"
    assert first["runtime_version"] == "0.0-fake"
    assert first["load_seconds"] == 2.0 and first["unloaded"] is True
    assert first["score"] == {"passed": 2, "total": 16}
    assert first["cases"][0]["resident_bytes"] == 1234
    assert first["cases"][0]["generated_per_second"] == 10.0
    assert first["cases"][0]["reasoning_chars"] == 1
    assert second["kind"] == "llama" and second["name"] == "m"
    assert second["server_version"] == "version: fake (build 1)"
    assert second["command"][second["command"].index("-c") + 1] == "8192"
    assert second["score"] == {"passed": 0, "total": 16}
    assert [case["name"] for case in second["cases"]] == [
        "zh-short",
        "math",
        "code",
        "vision",
    ]
    assert second["peak_rss_bytes"] > 0 and second["exit"] is None
    requests = [body for path, body in ollama.seen if path == "/api/generate"]
    assert [body["keep_alive"] for body in requests] == ["2m"] * 4 + [0]
    assert [body["think"] for body in requests[:4]] == [False, True, False, False]
    assert all(
        body["options"] == {"temperature": 0.7, "top_p": 0.8, "num_predict": 2048, "num_ctx": 8192}
        for body in requests[:4]
    )
    vision = requests[3]
    assert vision["images"] == [base64.b64encode(b"png bytes").decode()]
    rows = list(out.glob("answer-score-*.rows.jsonl"))
    assert len(rows) == 1
    assert len([line for line in rows[0].read_text().splitlines() if line.strip()]) == 8
    assert list(out.glob("answer-score-*-m.log"))


def test_answer_score_skips_the_vision_case_without_an_image(
    tmp_path, monkeypatch, fake_environment, fake_ollama, one_report
):
    out = fake_environment()
    ollama = fake_ollama()
    monkeypatch.setattr(answer_score, "OLLAMA", ollama.url)
    try:
        assert answer_score.main(["ollama:o", "llama:m"]) == 0
    finally:
        ollama.close()
    record = one_report(out, "answer-score")
    skipped = f"{tmp_path / 'missing.png'} not found"
    for target in record["targets"]:
        assert target["cases"][3] == {
            "target": f"{target['kind']}:{target['name']}",
            "name": "vision",
            "skipped": skipped,
        }
    asked = [body for _path, body in ollama.seen if body.get("keep_alive") == "2m"]
    assert len(asked) == 3


def test_answer_score_refuses_wrong_runtime_or_unknown_model(
    tmp_path, monkeypatch, fake_environment
):
    fake_environment()
    with pytest.raises(SystemExit, match="not ollama"):
        answer_score.main(["ollama:m"])
    with pytest.raises(SystemExit, match="no model 'nope'"):
        answer_score.main(["llama:nope"])


def test_answer_score_records_an_unreachable_ollama_and_exits_nonzero(
    tmp_path, monkeypatch, fake_environment, fake_ollama, one_report
):
    out = fake_environment()
    ollama = fake_ollama()
    url = ollama.url
    ollama.close()
    monkeypatch.setattr(answer_score, "OLLAMA", url)
    with pytest.raises(SystemExit, match="every target failed"):
        answer_score.main(["ollama:o"])
    target = one_report(out, "answer-score")["targets"][0]
    assert target["error"].startswith("ollama not reachable")
    assert target["score"] == {"passed": 0, "total": 0}


def test_answer_score_starts_nothing_after_an_ollama_model_that_stays_resident(
    tmp_path, monkeypatch, fake_environment, fake_ollama, one_report
):
    out = fake_environment()
    ollama = fake_ollama(sticky=True)
    monkeypatch.setattr(answer_score, "OLLAMA", ollama.url)
    monkeypatch.setattr(answer_score, "UNLOAD_TIMEOUT", 0)
    try:
        with pytest.raises(SystemExit, match="a target failed"):
            answer_score.main(["ollama:o", "llama:m"])
    finally:
        ollama.close()
    first, second = one_report(out, "answer-score")["targets"]
    assert first["unloaded"] is False and first["error"] == "O-Q4 still resident after the unload"
    assert second == {
        "kind": "llama",
        "name": "m",
        "cases": [],
        "score": {"passed": 0, "total": 0},
        "error": "not started: ollama:o is still resident",
    }
    assert sorted(p.name for p in out.iterdir() if p.suffix == ".log") == []


def test_answer_score_stops_an_ollama_target_at_the_memory_line(
    tmp_path, monkeypatch, fake_environment, fake_ollama, one_report
):
    out = fake_environment()
    monkeypatch.setattr(harness, "pressure_level", lambda: 2)
    ollama = fake_ollama()
    monkeypatch.setattr(answer_score, "OLLAMA", ollama.url)
    try:
        with pytest.raises(SystemExit, match="every target failed"):
            answer_score.main(["ollama:o"])
    finally:
        ollama.close()
    target = one_report(out, "answer-score")["targets"][0]
    assert target["kill_reason"] == "pressure" and target["cases"] == []
    assert target["error"] == "stopped at the memory line: pressure"
    assert target["unloaded"] is True


def test_answer_score_marks_a_target_that_answered_nothing(
    tmp_path, monkeypatch, fake_environment, fake_ollama, one_report
):
    out = fake_environment()
    ollama = fake_ollama(status=404)
    monkeypatch.setattr(answer_score, "OLLAMA", ollama.url)
    try:
        with pytest.raises(SystemExit, match="every target failed"):
            answer_score.main(["ollama:o"])
    finally:
        ollama.close()
    target = one_report(out, "answer-score")["targets"][0]
    assert target["error"] == "no case was answered"
    assert [case["name"] for case in target["cases"]] == ["zh-short", "math", "code", "vision"]


def test_answer_score_writes_the_report_when_a_server_cannot_start(
    tmp_path, monkeypatch, fake_environment, fake_ollama, one_report
):
    out = fake_environment()
    loaded = catalog.load()
    runtimes = dict(loaded.runtimes)
    runtimes["llama-cpp"] = catalog.Runtime("llama-cpp", "command", str(tmp_path / "missing"))
    monkeypatch.setattr(
        catalog, "load", lambda: catalog.Catalog({}, loaded.models, runtimes, {}, {})
    )
    ollama = fake_ollama()
    monkeypatch.setattr(answer_score, "OLLAMA", ollama.url)
    try:
        with pytest.raises(SystemExit, match="a target failed"):
            answer_score.main(["ollama:o", "llama:m"])
    finally:
        ollama.close()
    first, second = one_report(out, "answer-score")["targets"]
    assert set(first) == {
        "kind",
        "name",
        "model_id",
        "revision",
        "digest",
        "runtime_version",
        "context",
        "max_tokens",
        "resident_source",
        "load_seconds",
        "cases",
        "score",
        "peak_rss_bytes",
        "swap_peak_mib",
        "kill_reason",
        "unloaded",
    }
    assert first["score"] == {"passed": 2, "total": 10} and first["unloaded"] is True
    assert second["error"].startswith("SystemExit: ") and "cannot start" in second["error"]


def test_answer_score_keeps_the_kill_reason_of_a_llama_target(
    tmp_path, monkeypatch, fake_environment, one_report
):
    out = fake_environment()
    monkeypatch.setattr(harness, "swap_used_mib", lambda: host.SWAP_STOP_MIB + 1.0)
    with pytest.raises(SystemExit, match="every target failed"):
        answer_score.main(["llama:m"])
    target = one_report(out, "answer-score")["targets"][0]
    assert target["kill_reason"] == "swap" and target["error"] == "server not ready: swap"
