"""The reasoning levels and one fake-server run of llama-reasoning."""

import hashlib

import pytest

from local_models.capabilities.text_generation.scripts import (
    llama_longctx,
    llama_reasoning,
)

harness = llama_longctx.harness


def test_efforts_parses_a_comma_list_and_refuses_an_empty_one():
    assert llama_reasoning.efforts("high, low ,off") == ["high", "low", "off"]
    with pytest.raises(SystemExit, match="no level given"):
        llama_reasoning.efforts(" , ")


def test_reasoning_asks_the_math_question_at_each_level_and_scores_it(
    tmp_path, monkeypatch, fake_environment, one_report
):
    out = fake_environment()
    calls = []

    def fake_ask(base, model_id, prompt, image, think, **kwargs):
        calls.append({"prompt": prompt, "think": think, "image": image, **kwargs})
        message = {"content": "3^7=2187，个位数字是1。", "reasoning_content": "先算幂"}
        return {
            "choices": [{"message": message}],
            "timings": {
                "prompt_n": 20,
                "predicted_n": 50,
                "predicted_per_second": 10.0,
            },
        }, 1.2

    monkeypatch.setattr(harness, "ask", fake_ask)
    assert llama_reasoning.main(["m", "--efforts", "high,off", "--max-tokens", "512"]) == 0
    record = one_report(out, "llama-reasoning-m")
    assert record["max_tokens"] == 512 and record["context"] == harness.CTX
    assert record["prompt"] == llama_reasoning.MATH_PROMPT
    assert set(record["sources"]) == {"llama_reasoning.py", "llama_smoke.py", "answer_rubric.py"}
    assert (
        record["chat_template_sha256"]
        == hashlib.sha256(b"{%- set effort = reasoning_effort or 'high' -%}").hexdigest()
    )
    assert [case["effort"] for case in record["cases"]] == ["high", "off"]
    assert record["switch"] == "reasoning_effort"
    # llama-server passes enable_thinking itself, so each level sends the value it needs.
    assert [call["template"] for call in calls] == [
        {"enable_thinking": True, "reasoning_effort": "high"},
        {"enable_thinking": False, "reasoning_effort": "off"},
    ]
    assert all(call["think"] is True for call in calls)
    assert all(call["max_tokens"] == 512 for call in calls)
    assert all(call["prompt"] == llama_reasoning.MATH_PROMPT for call in calls)
    first = record["cases"][0]
    assert first["reasoning_chars"] == len("先算幂")
    assert first["reasoning"] == "先算幂"
    assert first["score"] == {
        "passed": 2,
        "total": 2,
        "checks": {"3^7=2187": True, "units_digit=1": True},
    }
    assert first["generated_tokens"] == 50 and first["generated_per_second"] == 10.0


def test_reasoning_exits_nonzero_when_every_level_errors(
    tmp_path, monkeypatch, fake_environment, one_report
):
    out = fake_environment()

    def fail_ask(*args, **kwargs):
        raise OSError("connection refused")

    monkeypatch.setattr(harness, "ask", fail_ask)
    with pytest.raises(SystemExit, match="every case failed"):
        llama_reasoning.main(["m", "--efforts", "low"])
    record = one_report(out, "llama-reasoning-m")
    assert record["cases"] == [{"effort": "low", "error": "connection refused"}]


def test_reasoning_refuses_a_template_that_ignores_reasoning_effort(
    tmp_path, monkeypatch, fake_environment, one_report
):
    out = fake_environment()
    monkeypatch.setenv("FAKE_TEMPLATE", "{{ messages }}")
    with pytest.raises(SystemExit, match="reads neither"):
        llama_reasoning.main(["m", "--efforts", "low"])
    record = one_report(out, "llama-reasoning-m")
    assert record["error"] == "the chat template reads neither reasoning_effort nor enable_thinking"
    assert record["switch"] is None and record["cases"] == []


def test_reasoning_asks_an_enable_thinking_template_on_and_off(
    tmp_path, monkeypatch, fake_environment, one_report
):
    # Nemotron's template reads enable_thinking only, so its two levels are on and off.
    out = fake_environment()
    monkeypatch.setenv("FAKE_TEMPLATE", "{%- if enable_thinking %}<think>{% endif %}")
    calls = []

    def fake_ask(base, model_id, prompt, image, think, **kwargs):
        calls.append(kwargs["template"])
        return {"choices": [{"message": {"content": "3^7=2187，个位数字是1。"}}]}, 0.5

    monkeypatch.setattr(harness, "ask", fake_ask)
    assert llama_reasoning.main(["m"]) == 0
    record = one_report(out, "llama-reasoning-m")
    assert record["switch"] == "enable_thinking"
    assert [case["effort"] for case in record["cases"]] == ["on", "off"]
    assert calls == [{"enable_thinking": True}, {"enable_thinking": False}]


def test_reasoning_refuses_a_level_the_switch_does_not_have(
    tmp_path, monkeypatch, fake_environment, one_report
):
    out = fake_environment()
    monkeypatch.setenv("FAKE_TEMPLATE", "{%- if enable_thinking %}<think>{% endif %}")
    with pytest.raises(SystemExit, match="not a level of enable_thinking"):
        llama_reasoning.main(["m", "--efforts", "high,off"])
    record = one_report(out, "llama-reasoning-m")
    assert record["error"] == "high not a level of enable_thinking (on, off)"
    assert record["cases"] == []


def test_reasoning_reports_a_server_that_never_becomes_ready(
    tmp_path, monkeypatch, fake_environment, one_report
):
    out = fake_environment(mode="never-ready")
    monkeypatch.setattr(harness, "LOAD_TIMEOUT", 0)
    with pytest.raises(SystemExit, match="server not ready: load-timeout"):
        llama_reasoning.main(["m", "--efforts", "low"])
    assert one_report(out, "llama-reasoning-m")["load_seconds"] is None
