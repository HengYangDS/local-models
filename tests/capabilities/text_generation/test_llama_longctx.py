"""The long-context needle prompts and one fake-server run of llama-long-context."""

import hashlib
import json

import pytest

from local_models.capabilities.text_generation.scripts import (
    llama_longctx,
)
from local_models.core import fixtures

harness = llama_longctx.harness


def test_needle_text_inserts_from_the_end_and_keeps_the_base_length_plus_sentences():
    filler = "甲乙丙丁" * 10
    body = llama_longctx.needle_text(filler, 40, [(0.0, "ZQ-A"), (0.5, "ZQ-B")])
    assert body.startswith("内部仓库编号 ZQ-A，请记住。")
    assert body.index("ZQ-A") < body.index("ZQ-B")
    assert len(body) == 40 + len("内部仓库编号 ZQ-A，请记住。") + len("内部仓库编号 ZQ-B，请记住。")


def test_cases_cover_the_five_edges_and_the_ten_needle_question():
    filler = "甲乙丙丁" * 100
    built = list(llama_longctx.cases(filler, 100, 1.5))
    assert [name for name, *_ in built] == [
        "edge-00",
        "edge-10",
        "edge-50",
        "edge-90",
        "edge-99",
        "multi-10",
    ]
    assert [cap for *_, cap in built] == [160, 160, 160, 160, 160, 200]
    for _name, pos, text, codes, question, _cap in built:
        assert question
        expected = int(100 * 1.5) + sum(len(f"内部仓库编号 {code}，请记住。") for code in codes)
        assert len(text) == expected
        assert all(code in text for code in codes)
        assert (pos is None) == (len(codes) == 10)
    multi = built[-1]
    assert multi[1] is None and len(multi[3]) == 10
    assert multi[3][0] == "ZQ-N00-4000" and multi[3][-1] == "ZQ-N09-4009"


def test_long_context_run_writes_rows_and_report(
    tmp_path, monkeypatch, fake_environment, one_report
):
    out = fake_environment()
    assert llama_longctx.main(["m", "--ctx", "20"]) == 0
    record = one_report(out, "llama-longctx-m")
    filler = fixtures.load("long-context-filler")["filler"]
    assert record["context"] == 20
    assert record["chars_per_token"] == 2.0
    assert record["filler_sha256"] == hashlib.sha256(filler.encode()).hexdigest()
    assert record["window"] == 20 + llama_longctx.HEADROOM
    assert record["command"][record["command"].index("-c") + 1] == str(20 + llama_longctx.HEADROOM)
    assert record["server_version"] == "version: fake (build 1)"
    assert record["load_seconds"] is not None
    cases = record["cases"]
    assert [case["name"] for case in cases] == [
        "edge-00",
        "edge-10",
        "edge-50",
        "edge-90",
        "edge-99",
        "multi-10",
    ]
    assert cases[0]["code"] == "ZQ-EDGE-00" and cases[0]["hit"] is False
    assert cases[0]["prompt_tokens"] == 10 and cases[0]["generated_tokens"] == 3
    text = llama_longctx.needle_text(filler, 40, [(0.0, "ZQ-EDGE-00")])
    assert cases[0]["prompt_chars"] == len(text) + 2 + len(llama_longctx.EDGE_QUESTION)
    multi = cases[-1]
    assert multi["found"] == 0 and len(multi["missing"]) == 10 and multi["invented"] == []
    assert record["peak_rss_bytes"] > 0
    rows = list(out.glob("llama-longctx-m-*.rows.jsonl"))
    assert len(rows) == 1
    assert [json.loads(line) for line in rows[0].read_text().splitlines()] == cases
    assert list(out.glob("llama-longctx-m-*.log"))


def test_long_context_counts_found_missing_and_invented_codes(
    tmp_path, monkeypatch, fake_environment, one_report
):
    out = fake_environment()

    def fake_ask(base, model_id, prompt, image, think, **kwargs):
        answer = "形如 ZQ-Nxx-xxxx：\nZQ-N00-4000\nZQ-EXTRA-1" if "ZQ-N" in prompt else "ZQ-EDGE-50"
        return {
            "choices": [{"message": {"content": answer}}],
            "timings": {"prompt_n": 100},
        }, 0.1

    monkeypatch.setattr(harness, "ask", fake_ask)
    assert llama_longctx.main(["m", "--ctx", "20"]) == 0
    cases = {case["name"]: case for case in one_report(out, "llama-longctx-m")["cases"]}
    assert cases["edge-50"]["hit"] is True and cases["edge-00"]["hit"] is False
    assert cases["edge-50"]["finish_reason"] is None and cases["edge-50"]["cached_tokens"] is None
    assert cases["multi-10"]["found"] == 1
    assert len(cases["multi-10"]["missing"]) == 9
    assert cases["multi-10"]["invented"] == ["ZQ-EXTRA-1"]


def test_long_context_reports_a_server_that_never_becomes_ready(
    tmp_path, monkeypatch, fake_environment, one_report
):
    out = fake_environment(mode="never-ready")
    monkeypatch.setattr(harness, "LOAD_TIMEOUT", 0)
    with pytest.raises(SystemExit, match="server not ready: load-timeout"):
        llama_longctx.main(["m", "--ctx", "20"])
    record = one_report(out, "llama-longctx-m")
    assert record["load_seconds"] is None and record["cases"] == []


def test_long_context_exits_nonzero_when_every_case_errors(
    tmp_path, monkeypatch, fake_environment, one_report
):
    out = fake_environment(mode="fail-posts")
    with pytest.raises(SystemExit, match="every case failed"):
        llama_longctx.main(["m", "--ctx", "20"])
    record = one_report(out, "llama-longctx-m")
    assert len(record["cases"]) == 6 and all("error" in case for case in record["cases"])


def test_long_context_only_runs_the_named_case(tmp_path, monkeypatch, fake_environment, one_report):
    out = fake_environment()
    assert llama_longctx.main(["m", "--ctx", "20", "--only", "multi-10"]) == 0
    record = one_report(out, "llama-longctx-m")
    assert record["only"] == "multi-10"
    assert [case["name"] for case in record["cases"]] == ["multi-10"]


def test_long_context_refuses_an_unknown_only_name(
    tmp_path, monkeypatch, fake_environment, one_report
):
    out = fake_environment()
    with pytest.raises(SystemExit) as error:
        llama_longctx.main(["m", "--ctx", "20", "--only", "edge-40"])
    assert error.value.code == 2
    assert not list(out.glob("llama-longctx-m-*"))
    assert not (tmp_path / "server.pid").exists()


def test_long_context_refuses_a_server_without_tokenize(
    tmp_path, monkeypatch, fake_environment, one_report
):
    # Prompts are sized by the model's own tokenizer, so a server that cannot count is no run.
    out = fake_environment(mode="no-tokenize")
    with pytest.raises(SystemExit, match="/tokenize"):
        llama_longctx.main(["m", "--ctx", "20"])
    record = one_report(out, "llama-longctx-m")
    assert record["error"] == "/tokenize: HTTP Error 404: Not Found"
    assert record["chars_per_token"] is None and record["cases"] == []
