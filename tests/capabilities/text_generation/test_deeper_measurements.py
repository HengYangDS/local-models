"""The rubric, the long-context needles, the reasoning levels and the two-target score run."""

import base64
import hashlib
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from local_models import cli
from local_models.capabilities.text_generation.scripts import (
    answer_rubric,
    answer_score,
    llama_longctx,
    llama_reasoning,
)
from local_models.core import catalog, fixtures

# The scripts import their siblings as top-level modules (they run under -I with their own
# directory on sys.path), so patches go on that module, not on the package path.
harness = llama_longctx.harness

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
            self.reply(200 if self.server.ready else 503, {"status": "ok"})
        elif self.path == "/props":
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
server.model_path = args.m

def become_ready():
    if mode != "never-ready":
        time.sleep(0.3)
        server.ready = True

threading.Thread(target=become_ready, daemon=True).start()
server.serve_forever()
"""


def write_script(path: Path, text: str) -> Path:
    path.write_text(text)
    path.chmod(0o755)
    return path


def fake_environment(tmp_path, monkeypatch, mode=""):
    """A fake llama-server wrapper, two catalog models, and evidence in tmp_path."""
    out = tmp_path / "evidence"
    server = write_script(tmp_path / "fake_server.py", FAKE_SERVER)
    wrapper = tmp_path / "llama-server"
    write_script(wrapper, f'#!/bin/sh\nexec "{sys.executable}" "{server}" "$@"\n')
    package = tmp_path / "models" / "pkg"
    package.mkdir(parents=True)
    (package / "M-Q4.gguf").write_bytes(b"not a real model")
    (package / "mmproj-M.gguf").write_bytes(b"not a real projector")
    models = {
        "m": catalog.Model("m", "M-Q4", "llama-cpp", "hf:x/y", "r1", "MIT", "pkg"),
        "o": catalog.Model("o", "O-Q4", "ollama", "ollama:O-Q4", "", "Apache-2.0"),
    }
    runtimes = {
        "llama-cpp": catalog.Runtime("llama-cpp", "command", str(wrapper)),
        "ollama": catalog.Runtime("ollama", "command", "ollama"),
    }
    monkeypatch.setattr(catalog, "load", lambda: catalog.Catalog({}, models, runtimes, {}, {}))
    monkeypatch.setattr(harness.paths, "models", lambda name: str(tmp_path / "models"))
    monkeypatch.setattr(harness, "OUT", out)
    monkeypatch.setattr(harness, "IMAGE", tmp_path / "missing.png")
    monkeypatch.setattr(harness, "swap_used_mib", lambda: 100.0)
    monkeypatch.setattr(harness, "pressure_level", lambda: 1)
    monkeypatch.setenv("FAKE_MODE", mode)
    monkeypatch.setenv("FAKE_PIDFILE", str(tmp_path / "server.pid"))
    return out


class FakeOllama:
    """An in-process stand-in for the Ollama HTTP API, with a resident flag for /api/ps."""

    def __init__(self, response: str = "专家 路由"):
        self.seen: list[tuple[str, dict]] = []
        self.unloaded = False
        self.response = response
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def reply(self, payload):
                data = json.dumps(payload).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                if self.path == "/api/version":
                    self.reply({"version": "0.0-fake"})
                elif self.path == "/api/tags":
                    self.reply({"models": [{"name": "O-Q4", "digest": "sha256:abc"}]})
                elif self.path == "/api/ps":
                    entry = {"name": "O-Q4", "model": "O-Q4", "size": 1234}
                    self.reply({"models": [] if outer.unloaded else [entry]})

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                outer.seen.append((self.path, body))
                if body.get("keep_alive") == 0:
                    outer.unloaded = True
                    self.reply({"done": True})
                    return
                self.reply(
                    {
                        "response": outer.response,
                        "thinking": "t",
                        "eval_count": 5,
                        "eval_duration": 500_000_000,
                        "prompt_eval_count": 10,
                        "prompt_eval_duration": 100_000_000,
                        "load_duration": 2_000_000_000,
                    }
                )

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def one_report(out: Path, prefix: str) -> dict:
    reports = list(out.glob(f"{prefix}-*.json"))
    assert len(reports) == 1
    return json.loads(reports[0].read_text())


def test_zh_short_needs_an_expert_word_and_a_sparsity_word():
    good = answer_rubric.zh_short("混合专家模型是稀疏激活的，每个词只路由到少数专家子集。")
    assert good == {"names_experts": True, "explains_sparsity": True}
    bad = answer_rubric.zh_short("这是一个很强的模型。")
    assert bad == {"names_experts": False, "explains_sparsity": False}


@pytest.mark.parametrize(
    "text",
    [
        "3 的 7 次方是 2187，3 的 100 次方的个位数字是 1。",
        "3^7=2187，末位为1",
        # The two Qwen4 answers of 2026-12-19, cut to their conclusions.
        "所以 **3⁷ = 2187**。余数为 0，说明 3¹⁰⁰ 对应周期中的第 4 个位置，即个位为 **1**。",
        "所以 **3⁷ = 2187**。$$\\boxed{3^{100} \\text{ 的个位数字是 } 1}$$",
    ],
)
def test_math_needs_2187_and_a_units_digit_of_one(text):
    assert answer_rubric.math(text) == {"3^7=2187": True, "units_digit=1": True}


@pytest.mark.parametrize(
    "text",
    [
        "3^7=2187，个位数字是 7。",
        "3^7=2187，个位数字循环为 3,9,7,1，所以是 7。",
        "3^7=2187，个位依次为 3、9、7、1 循环，答案是 7。",
        "3^7=2187，末位数字循环为一个周期。",
        "3^7=2187，个位数字是 10。",
    ],
)
def test_math_rejects_a_wrong_or_cycle_listed_units_digit(text):
    assert answer_rubric.math(text) == {"3^7=2187": True, "units_digit=1": False}


def test_code_runs_the_fenced_function_in_a_child_and_passes_all_six_checks():
    correct = """说明：
```python
def chunk(lst, n):
    if n <= 0 or not lst:
        return []
    return [lst[i:i + n] for i in range(0, len(lst), n)]
```
"""
    assert answer_rubric.code(correct) == dict.fromkeys(
        ["split", "even", "short", "empty", "zero", "negative"], True
    )


def test_code_passes_a_guard_that_raises_its_own_value_error():
    raising = """```python
def chunk(lst, n):
    if n <= 0:
        raise ValueError(f"n 必须为正整数，当前值: {n}")
    if not lst:
        return []
    return [lst[i:i + n] for i in range(0, len(lst), n)]
```"""
    assert answer_rubric.code(raising) == dict.fromkeys(
        ["split", "even", "short", "empty", "zero", "negative"], True
    )


def test_code_fails_the_zero_check_for_a_function_without_a_guard():
    # range()'s own ValueError for a zero step is no guard; a negative step gives an empty range.
    missing_guard = """```python
def chunk(lst, n):
    return [lst[i:i + n] for i in range(0, len(lst), n)]
```"""
    result = answer_rubric.code(missing_guard)
    assert result == dict(split=True, even=True, short=True, empty=True, zero=False, negative=True)


def test_code_scores_zero_for_a_syntax_error_a_missing_function_and_a_hang(monkeypatch):
    none_pass = dict.fromkeys(["split", "even", "short", "empty", "zero", "negative"], False)
    assert answer_rubric.code("```python\ndef chunk(:\n```") == none_pass
    assert answer_rubric.code("没有代码") == none_pass
    monkeypatch.setattr(answer_rubric, "CODE_TIMEOUT", 0.3)
    hang = "```python\ndef chunk(lst, n):\n    while True:\n        pass\n```"
    assert answer_rubric.code(hang) == none_pass


def test_extract_code_prefers_the_last_block_with_the_function():
    text = "```python\ndef chunk(a, b):\n    return []\n```\n```python\nprint(1)\n```"
    assert "def chunk" in answer_rubric.extract_code(text)
    assert answer_rubric.extract_code("def chunk(a, b): return []") == "def chunk(a, b): return []"
    assert answer_rubric.extract_code("```python\nx = 1\n```") == "x = 1\n"
    assert answer_rubric.extract_code("nothing here") is None


def test_vision_checks_the_title_the_bar_count_and_each_label_with_its_value():
    good = (
        "标题是「本地模型评测 · 视觉测试」，共有 4 根柱子："
        "文本 0.82，图像 0.64，音频 0.41，视频 0.27。"
    )
    assert all(answer_rubric.vision(good).values())
    bad = "标题是测试，有3根柱子：文本 0.1，图像 0.2，音频 0.3，视频 0.4。"
    result = answer_rubric.vision(bad)
    assert result["title"] is False and result["bars_4"] is False
    assert result["文本=0.82"] is False and result["视频=0.27"] is False


def test_tally_and_source_hash():
    assert answer_rubric.tally({"a": True, "b": False}) == {
        "passed": 1,
        "total": 2,
        "checks": {"a": True, "b": False},
    }
    digest = answer_rubric.source_sha256()
    assert len(digest) == 64 and int(digest, 16) >= 0


def test_needle_text_inserts_from_the_end_and_keeps_the_base_length_plus_sentences():
    filler = "甲乙丙丁" * 10
    body = llama_longctx.needle_text(filler, 40, [(0.0, "ZQ-A"), (0.5, "ZQ-B")])
    assert body.startswith("内部仓库编号 ZQ-A，请记住。")
    assert body.index("ZQ-A") < body.index("ZQ-B")
    assert len(body) == 40 + len("内部仓库编号 ZQ-A，请记住。") + len("内部仓库编号 ZQ-B，请记住。")


def test_cases_cover_the_five_edges_and_the_ten_needle_question():
    filler = "甲乙丙丁" * 100
    built = list(llama_longctx.cases(filler, 100))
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
        expected = int(100 * llama_longctx.CHARS_PER_TOKEN) + sum(
            len(f"内部仓库编号 {code}，请记住。") for code in codes
        )
        assert len(text) == expected
        assert all(code in text for code in codes)
        assert (pos is None) == (len(codes) == 10)
    multi = built[-1]
    assert multi[1] is None and len(multi[3]) == 10
    assert multi[3][0] == "ZQ-N00-4000" and multi[3][-1] == "ZQ-N09-4009"


def test_long_context_run_writes_rows_and_report(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch)
    assert llama_longctx.main(["m", "--ctx", "20"]) == 0
    record = one_report(out, "llama-longctx-m")
    filler = fixtures.load("long-context-filler")["filler"]
    assert record["context"] == 20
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
    text = llama_longctx.needle_text(
        filler, int(20 * llama_longctx.CHARS_PER_TOKEN), [(0.0, "ZQ-EDGE-00")]
    )
    assert cases[0]["prompt_chars"] == len(text) + 2 + len(llama_longctx.EDGE_QUESTION)
    multi = cases[-1]
    assert multi["found"] == 0 and len(multi["missing"]) == 10 and multi["invented"] == []
    assert record["peak_rss_bytes"] > 0
    rows = list(out.glob("llama-longctx-m-*.rows.jsonl"))
    assert len(rows) == 1
    assert [json.loads(line) for line in rows[0].read_text().splitlines()] == cases
    assert list(out.glob("llama-longctx-m-*.log"))


def test_long_context_counts_found_missing_and_invented_codes(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch)

    def fake_ask(base, model_id, prompt, image, think, **kwargs):
        answer = "ZQ-N00-4000\nZQ-EXTRA-1" if "ZQ-N" in prompt else "ZQ-EDGE-50"
        return {
            "choices": [{"message": {"content": answer}}],
            "timings": {"prompt_n": 100},
        }, 0.1

    monkeypatch.setattr(harness, "ask", fake_ask)
    assert llama_longctx.main(["m", "--ctx", "20"]) == 0
    cases = {case["name"]: case for case in one_report(out, "llama-longctx-m")["cases"]}
    assert cases["edge-50"]["hit"] is True and cases["edge-00"]["hit"] is False
    assert cases["multi-10"]["found"] == 1
    assert len(cases["multi-10"]["missing"]) == 9
    assert cases["multi-10"]["invented"] == ["ZQ-EXTRA-1"]


def test_long_context_reports_a_server_that_never_becomes_ready(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch, mode="never-ready")
    monkeypatch.setattr(harness, "LOAD_TIMEOUT", 0)
    with pytest.raises(SystemExit, match="server not ready: load-timeout"):
        llama_longctx.main(["m", "--ctx", "20"])
    record = one_report(out, "llama-longctx-m")
    assert record["load_seconds"] is None and record["cases"] == []


def test_long_context_exits_nonzero_when_every_case_errors(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch, mode="fail-posts")
    with pytest.raises(SystemExit, match="every case failed"):
        llama_longctx.main(["m", "--ctx", "20"])
    record = one_report(out, "llama-longctx-m")
    assert len(record["cases"]) == 6 and all("error" in case for case in record["cases"])


def test_efforts_parses_a_comma_list_and_refuses_an_empty_one():
    assert llama_reasoning.efforts("high, low ,off") == ["high", "low", "off"]
    with pytest.raises(SystemExit, match="no level given"):
        llama_reasoning.efforts(" , ")


def test_reasoning_asks_the_math_question_at_each_level_and_scores_it(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch)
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
    assert record["rubric_sha256"] == answer_rubric.source_sha256()
    assert [case["effort"] for case in record["cases"]] == ["high", "off"]
    assert [call["template"] for call in calls] == [
        {"reasoning_effort": "high"},
        {"reasoning_effort": "off"},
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


def test_reasoning_exits_nonzero_when_every_level_errors(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch)

    def fail_ask(*args, **kwargs):
        raise OSError("connection refused")

    monkeypatch.setattr(harness, "ask", fail_ask)
    with pytest.raises(SystemExit, match="every case failed"):
        llama_reasoning.main(["m", "--efforts", "low"])
    record = one_report(out, "llama-reasoning-m")
    assert record["cases"] == [{"effort": "low", "error": "connection refused"}]


def test_reasoning_reports_a_server_that_never_becomes_ready(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch, mode="never-ready")
    monkeypatch.setattr(harness, "LOAD_TIMEOUT", 0)
    with pytest.raises(SystemExit, match="server not ready: load-timeout"):
        llama_reasoning.main(["m", "--efforts", "low"])
    assert one_report(out, "llama-reasoning-m")["load_seconds"] is None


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


def test_answer_score_runs_ollama_then_llama_with_the_same_requests(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch)
    image = tmp_path / "pic.png"
    image.write_bytes(b"png bytes")
    monkeypatch.setattr(harness, "IMAGE", image)
    ollama = FakeOllama()
    monkeypatch.setattr(answer_score, "OLLAMA", ollama.url)
    try:
        assert answer_score.main(["ollama:o", "llama:m"]) == 0
    finally:
        ollama.close()
    record = one_report(out, "answer-score")
    assert record["context"] == 8192 and record["max_tokens"] == 2048
    assert record["temperature"] == 0.7 and record["top_p"] == 0.8
    assert record["image_sha256"] == hashlib.sha256(b"png bytes").hexdigest()
    assert record["rubric_sha256"] == answer_rubric.source_sha256()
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


def test_answer_score_skips_the_vision_case_without_an_image(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch)
    ollama = FakeOllama()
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


def test_answer_score_refuses_wrong_runtime_or_unknown_model(tmp_path, monkeypatch):
    fake_environment(tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match="not ollama"):
        answer_score.main(["ollama:m"])
    with pytest.raises(SystemExit, match="no model 'nope'"):
        answer_score.main(["llama:nope"])


def test_answer_score_records_an_unreachable_ollama_and_exits_nonzero(tmp_path, monkeypatch):
    out = fake_environment(tmp_path, monkeypatch)
    ollama = FakeOllama()
    url = ollama.url
    ollama.close()
    monkeypatch.setattr(answer_score, "OLLAMA", url)
    with pytest.raises(SystemExit, match="every target failed"):
        answer_score.main(["ollama:o"])
    target = one_report(out, "answer-score")["targets"][0]
    assert target["error"].startswith("ollama not reachable")
    assert target["score"] == {"passed": 0, "total": 0}


def test_the_three_deeper_evaluations_are_declared_heavy():
    declared = cli.evaluations_of("text-generation")
    for name in ("llama-long-context", "llama-reasoning", "answer-score"):
        assert declared[name].heavy


def test_the_scripts_share_one_harness_and_one_rubric_module():
    assert llama_reasoning.harness is harness and answer_score.harness is harness
    assert llama_reasoning.answer_rubric is answer_score.answer_rubric
