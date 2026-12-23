"""The sidecar's behavior without a model: agreement, control replies, validation, quotes, warming.

Each case calls the sidecar's own functions with a stand-in for the model. The warming case swaps
the module's `_api`, `start_load` and `memory_check` and restores them afterwards.
"""

import io
import json
import subprocess

from local_models.capabilities.instruction_extraction import judge
from local_models.capabilities.instruction_extraction.judge import (
    CONTEXT_LIMIT,
    KEEP_ALIVE,
    NUM_CTX,
    RUNNER_OPTIONS,
    THINK,
    NotReady,
    build_prompt,
    decide,
    ready,
    split_quote,
)
from local_models.core import catalog

START_LOAD = judge.start_load


def test_the_sidecar_sends_what_the_catalog_declares():
    """No consumer declares the sidecar, so `doctor` does not compare it with the catalog."""
    c = catalog.load()
    capability = c.capability("instruction-extraction")
    models = capability.chosen + capability.alternatives
    assert judge.DEFAULT_MODEL in {c.models[name].id for name in models}
    assert KEEP_ALIVE == c.runtimes["ollama"].keep_alive


def test_sidecar_behaviour(monkeypatch):
    record = {
        "items": [
            {
                "id": "C-1",
                "level": "constraint",
                "state": "active",
                "words": "别把接口改坏",
                "reading": "改动不改变对外接口",
                "latest_version": 2,
            }
        ],
        "last_restated": {"entry": "C-1", "version": 2, "messages_ago": 1},
    }

    def no_model(*_):
        raise AssertionError("no model call for an agreement answer")

    out = decide({"message": {"text": "同意。"}, "record": record}, ask=no_model)
    assert out["kind"] == "confirm" and out["target"] == {"entry": "C-1", "version": 2}, out

    out = decide(
        {"message": {"text": "同意，但先不要动接口。"}, "record": record},
        ask=lambda s, u: {
            "kind": "constraint",
            "reading": "先不要动接口",
            "language": "zh",
            "confidence": 0.9,
        },
    )
    assert out["kind"] == "constraint", out

    out = decide(
        {"message": {"text": "嗯"}, "record": {"items": [], "last_restated": None}},
        ask=lambda s, u: {"kind": "confirm", "target": {"entry": "C-1"}},
    )
    assert out["kind"] == "ambiguous" and "answer lists" in out["abstain_reason"], out

    out = decide(
        {"message": {"text": "加一条"}, "record": record},
        ask=lambda s, u: {"kind": "correction", "target": {"entry": "Z-9"}, "reading": "x"},
    )
    assert out["kind"] == "ambiguous", out

    out = decide(
        {"message": {"text": "加一条"}, "record": record},
        ask=lambda s, u: {
            "kind": "constraint",
            "reading": "[C-1 v2] " + "长" * 200,
            "language": "zh",
        },
    )
    assert out["kind"] == "ambiguous" and "over" in out["abstain_reason"], out

    out = decide(
        {"message": {"text": "加一条"}, "record": record},
        ask=lambda s, u: {
            "kind": "constraint",
            "reading": "[C-1 v2] 记录里加一条",
            "language": "zh",
            "confidence": 3,
        },
    )
    assert out["reading"] == "记录里加一条" and out["confidence"] == 1.0, out

    out = decide(
        {"message": {"text": "请把这条转给 Claude。", "origin_class": "relayed"}, "record": record},
        ask=no_model,
    )
    assert out["kind"] == "ambiguous" and "relayed" in out["abstain_reason"], out

    reply = (
        "# Re: 等你定的五件事 ## 决定 "
        "1. [B] DR-0029 可以按草稿落地吗？ → **可以，按草稿落** _(确认了建议)_ "
        "2. [C] beta.11 超出的两项，接受这一次吗？ → **接受这一次** _(确认了建议)_ "
        "3. [D] 候选条件里的仓库怎么数？ → **只数能读到的** _(确认了建议)_"
    )
    out = decide({"message": {"text": reply}, "record": record}, ask=no_model)
    assert out["kind"] == "decision" and len(out["answers"]) == 3, out
    assert out["answers"][0]["question"] == "DR-0029 可以按草稿落地吗？", out["answers"][0]
    assert out["answers"][0]["answer"] == "可以，按草稿落", out["answers"][0]
    assert out["answers"][2]["question"] == "候选条件里的仓库怎么数？", out["answers"][2]
    assert all(a["verdict"] == "confirm" for a in out["answers"]), out["answers"]

    out = decide(
        {"message": {"text": reply, "origin_class": "relayed"}, "record": record},
        ask=no_model,
    )
    assert out["kind"] == "ambiguous" and "relayed" in out["abstain_reason"], out

    for text in ("渠道 A → **走 B** _(随手写的)_", "改动方向：旧 → **新**", "把 A 改成 B"):
        out = decide(
            {"message": {"text": text}, "record": record},
            ask=lambda s, u: {"kind": "constraint", "reading": "改", "language": "zh"},
        )
        assert out["kind"] == "constraint", (text, out)
    out = decide(
        {"message": {"text": "加一条"}, "record": record},
        ask=lambda s, u: {"kind": "new_instruction", "reading": "加一条"},
    )
    assert out["kind"] == "ambiguous" and "unknown kind" in out["abstain_reason"], out

    def too_slow(*_):
        raise TimeoutError("timed out")

    out = decide({"message": {"text": "加一条"}, "record": record}, ask=too_slow)
    assert out["kind"] == "ambiguous" and "deadline" in out["abstain_reason"], out

    _, user = build_prompt(
        {
            "message": {"text": "继续"},
            "context": {"previous_agent_message": "长" * 9000, "answered_question": ""},
            "record": record,
        }
    )
    sent = json.loads(user)["context"]
    assert list(sent) == ["previous_agent_message"], sent
    assert len(sent["previous_agent_message"]) == CONTEXT_LIMIT, len(sent["previous_agent_message"])

    _, user = build_prompt({"message": {"text": "继续"}, "record": record})
    assert json.loads(user)["context"] is None

    # warming: the model loaded, nothing loaded, memory refused, another chat model, only an
    # embedding model
    started = []
    monkeypatch.setattr(judge, "start_load", lambda url, model: started.append(model))
    for loaded, fits, expect_start, expect_reason in (
        (["m"], False, False, None),
        ([], True, True, "loading it"),
        ([], False, False, "rule 9 refuses"),
        (["chat:27b"], True, False, "chat:27b is loaded"),
        (["embed:0.6b"], True, False, "embed:0.6b is loaded"),
    ):
        started.clear()
        reading = "swap used 1 MB, pressure level 1" if fits else "pressure level 2"
        monkeypatch.setattr(
            judge, "memory_check", lambda fits=fits, reading=reading: (fits, reading)
        )

        def fake_api(url, path, timeout=None, loaded=loaded):
            assert path == "/api/ps", path
            return {"models": [{"name": n} for n in loaded]}

        monkeypatch.setattr(judge, "_api", fake_api)
        try:
            ready("http://x/api/chat", "m")
            reason = None
        except NotReady as error:
            reason = str(error)
        assert (reason is None) == (expect_reason is None) and (
            not reason or expect_reason in reason
        ), reason
        assert bool(started) == expect_start, (loaded, started)

    def not_ready(*_):
        raise NotReady("model not loaded; loading it")

    out = decide({"message": {"text": "加一条"}, "record": record}, ask=not_ready)
    assert out["kind"] == "ambiguous" and "loading it" in out["abstain_reason"], out

    # The warm-up and the judged calls must send the same options, or Ollama reloads the runner
    # between them; that is the whole reason NUM_CTX and RUNNER_OPTIONS match Hindsight's own calls.
    sent = []
    with monkeypatch.context() as patch:
        patch.setattr(
            judge.subprocess, "Popen", lambda argv, **kw: sent.append(json.loads(argv[5]))
        )
        START_LOAD("http://x/api/chat", "m")
    assert sent == [
        {
            "model": "m",
            "keep_alive": KEEP_ALIVE,
            "think": THINK,
            "options": {"num_ctx": NUM_CTX, **RUNNER_OPTIONS},
        }
    ], sent

    # A quoted passage is the agent's text the person replies to, not the person's words.
    seen = []
    out = decide(
        {
            "message": {"text": "<!-- attach -->\n> 改用 open --command 的路线\n> \n\n怎么解决"},
            "record": record,
        },
        ask=lambda system, user: (
            seen.append(json.loads(user)) or {"kind": "question", "reading": "问怎么解决"}
        ),
    )
    assert seen[0]["message"] == "怎么解决", seen
    assert seen[0]["context"] == {"quoted_passage": "改用 open --command 的路线"}, seen
    out = decide(
        {"message": {"text": "<!-- attach -->\n> 只有引用"}, "record": record}, ask=too_slow
    )
    assert out["kind"] == "ambiguous" and "person's own" in out["abstain_reason"], out
    # A rendered form answer inside the quote is the agent's text: it must not become the
    # person's decision.
    form = (
        "<!-- attach -->\n"
        "> 1. [B] DR-0029 可以按草稿落地吗？ → **可以，按草稿落** _(确认了建议)_\n\n按照建议"
    )
    out = decide({"message": {"text": form}, "record": record}, ask=too_slow)
    assert set(out) == set(judge.abstain("")) and "deadline" in out["abstain_reason"], out
    assert split_quote("<!-- attach -->\n> p1\n\n> p2\n\n我的话") == ("我的话", "p1\np2"), (
        "two quoted blocks"
    )
    assert split_quote("\n<!-- attach -->\n> q\n\n话") == ("话", "q"), (
        "blank line before the marker"
    )
    assert split_quote("没有标记\n> 引用") == ("没有标记\n> 引用", ""), "no marker: text unchanged"


def test_memory_check_reads_the_host_readers_verdict(monkeypatch):
    def run(argv, **options):
        assert argv[0] == judge.sys.executable and argv[-1] == "--memory-check"
        return subprocess.CompletedProcess(argv, 0, "swap used 1 GiB\npressure level 1\n", "")

    monkeypatch.setattr(judge.subprocess, "run", run)
    assert judge.memory_check() == (True, "pressure level 1")
    monkeypatch.setattr(
        judge.subprocess,
        "run",
        lambda argv, **options: subprocess.CompletedProcess(argv, 1, "", "pressure level 2"),
    )
    assert judge.memory_check() == (False, "pressure level 2")
    monkeypatch.setattr(
        judge.subprocess,
        "run",
        lambda argv, **options: subprocess.CompletedProcess(argv, 0, "", ""),
    )
    assert judge.memory_check() == (True, "exit 0")

    timeout = subprocess.TimeoutExpired(["reader"], 2)

    def hang(argv, **options):
        raise timeout

    monkeypatch.setattr(judge.subprocess, "run", hang)
    assert judge.memory_check() == (False, f"memory reader did not answer: {timeout}")


def test_main_dry_run_prints_the_prompt_and_calls_no_model(monkeypatch, capsys):
    payload = {"message": {"text": "继续"}, "record": {"items": [], "last_restated": None}}
    monkeypatch.setattr(judge.sys, "stdin", io.StringIO(json.dumps(payload)))
    judge.main(["--dry-run"])
    system, user = build_prompt(payload)
    raw = capsys.readouterr().out
    assert raw.startswith('{\n  "schema_version": 1,\n  "ok": true,\n') and raw.endswith("}\n")
    assert json.loads(raw) == {"schema_version": 1, "ok": True, "system": system, "user": user}


def test_main_reads_the_payload_and_prints_the_answer(monkeypatch, capsys):
    payload = {
        "message": {"text": "加一条约束"},
        "record": {
            "items": [{"id": "C-1", "level": "constraint", "state": "active"}],
            "last_restated": None,
        },
    }
    monkeypatch.setattr(judge.sys, "stdin", io.StringIO(json.dumps(payload)))
    ordered = []
    monkeypatch.setattr(judge, "ready", lambda url, model: ordered.append(("ready", url, model)))
    monkeypatch.setattr(
        judge,
        "ask_ollama",
        lambda system, user, url, model, **options: (
            ordered.append(("ask", model))
            or {"kind": "constraint", "reading": "加一条", "language": "zh", "confidence": 0.9}
        ),
    )
    judge.main(["--model", "m", "--url", "http://x/api/chat"])
    answer = json.loads(capsys.readouterr().out)
    assert list(answer)[:2] == ["schema_version", "ok"]
    assert answer["schema_version"] == 1 and answer["ok"] is True
    assert answer["kind"] == "constraint" and answer["reading"] == "加一条"
    assert ordered == [("ready", "http://x/api/chat", "m"), ("ask", "m")]


def test_sidecar_abstains_instead_of_crashing():
    record = {"items": [{"id": "C-1", "level": "constraint"}], "last_restated": None}
    payload = {"message": {"text": "加一条"}, "record": record}

    for answer in ({"kind": ["goal"]}, ["goal"], {"kind": "goal", "target": {"entry": ["C-1"]}}):
        out = decide(payload, ask=lambda s, u, a=answer: a)
        assert out["kind"] == "ambiguous" and out["abstain_reason"].startswith("invalid answer"), (
            out
        )

    errors = (ValueError("bad json"), KeyError("message"), OSError("connection lost"))
    for error in errors:

        def fail(*_, error=error):
            raise error

        out = decide(payload, ask=fail)
        assert out["kind"] == "ambiguous" and out["abstain_reason"].startswith(
            "model call failed"
        ), out

    # The deadline is wall-clock time: a call still running after it becomes an abstention.
    import time

    def slow(system, user):
        return judge.within(0.05, lambda: (time.sleep(0.5), {"kind": "task"})[1])

    out = decide(payload, ask=slow)
    assert out["kind"] == "ambiguous" and "deadline" in out["abstain_reason"], out


def test_main_abstains_when_the_model_call_fails(monkeypatch, capsys):
    payload = {"message": {"text": "加一条约束"}, "record": {"items": [], "last_restated": None}}
    monkeypatch.setattr(judge.sys, "stdin", io.StringIO(json.dumps(payload)))
    monkeypatch.setattr(judge, "ready", lambda url, model: None)

    def boom(*args, **options):
        raise OSError("connection reset")

    monkeypatch.setattr(judge, "ask_ollama", boom)
    assert judge.main(["--model", "m", "--url", "http://x/api/chat"]) is None
    answer = json.loads(capsys.readouterr().out)
    assert answer["schema_version"] == 1 and answer["ok"] is True
    assert answer["kind"] == "ambiguous" and "model call failed" in answer["abstain_reason"]


def test_rendered_answers_keep_the_word_inside_a_question():
    reply = (
        "## 决定 1. [B] 这个决定是谁做的？ → **我** _(确认了建议)_ "
        "2. [C] 要不要推翻上次的决定 → **推翻** _(拒绝了建议)_"
    )
    answers = judge.rendered_answers(reply)
    assert [a["question"] for a in answers] == ["这个决定是谁做的？", "要不要推翻上次的决定"], (
        answers
    )
    assert [a["verdict"] for a in answers] == ["confirm", "reject"]
