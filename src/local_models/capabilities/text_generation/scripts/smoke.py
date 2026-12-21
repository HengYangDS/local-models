"""Smoke-test one Ollama chat model on four prompts before a longer run.

Asks four questions in sequence — a short Chinese explanation, a multi-step arithmetic problem,
a small coding task, and a description of a local screenshot — and prints load time, prompt and
generation tokens, throughput and the server's resident state after each. It measures nothing
against a reference; it answers whether the model is wired up and how fast it is on this host.

Surveyed 2026-12-14 (tool-survey "Ollama 模型冒烟测试"): no installed skill or library entry
covers it; cli-hub offers the `ollama` CLI, which drives the same REST API but prints no
per-case token counts or resident-state readings. This script stays.

Usage: local-models eval text-generation smoke [base_url] [model]
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import base64
import json
import time
import urllib.request

from local_models.core import screen
from local_models.core.paths import LOOSE

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:11434"
MODEL = sys.argv[2] if len(sys.argv) > 2 else "qwen4:35b-a3b-q4_K_M"


def post(path, payload):
    req = urllib.request.Request(
        BASE + path, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}
    )
    return json.load(urllib.request.urlopen(req, timeout=3600))


def get(path):
    return json.load(urllib.request.urlopen(BASE + path, timeout=30))


def ps():
    ms = get("/api/ps")["models"]
    return (
        "; ".join(
            f"{m['name']} resident={m['size'] / 2**30:.1f}GiB "
            f"vram={m.get('size_vram', 0) / 2**30:.1f}GiB "
            f"ctx={m.get('context_length')}"
            for m in ms
        )
        or "none"
    )


def run(name, body):
    """Ask one case; returns True when the model answered."""
    t0 = time.time()
    try:
        r = post("/api/generate", body)
    except Exception as e:
        screen.error(f"{name}: ERROR {e}")
        return False
    wall = time.time() - t0
    ev, ed = r.get("eval_count", 0), r.get("eval_duration", 1) / 1e9
    pe, pd = r.get("prompt_eval_count", 0), r.get("prompt_eval_duration", 1) / 1e9
    out = (r.get("response") or "").replace("\n", " ")
    screen.info(
        f"{name}: load={r.get('load_duration', 0) / 1000000000.0:.1f}s prompt={pe}tok/{pd:.2f}s "
        f"gen={ev}tok/{ed:.2f}s = {(ev / ed if ed else 0):.1f} tok/s wall={wall:.1f}s"
    )
    screen.info(" ".join(str(x) for x in ["   >>", out[:200]]))
    think = r.get("thinking") or ""
    if think:
        screen.info(f"   [thinking {len(think)} chars]")
    return True


image_path = LOOSE / "vision-test.png"
img = base64.b64encode(image_path.read_bytes()).decode() if image_path.exists() else None

cases = [
    ("zh-short", "用一句话解释什么是混合专家模型（MoE）。", False, None),
    ("math", "3 的 7 次方是多少？请逐步计算，并说明 3 的 100 次方的个位数字。", True, None),
    (
        "code",
        "用 Python 写一个函数 chunk(lst, n)，把列表按每 n 个切块，处理后置空 n<=0 与空列表的情况。",
        False,
        None,
    ),
    (
        "vision",
        "描述这张图：标题是什么、有几根柱子、每根柱子的标签和数值分别是多少？",
        False,
        [img] if img else None,
    ),
]
answered = 0
for name, prompt, think, images in cases:
    if name == "vision" and images is None:
        screen.info(f"{name}: skipped, {image_path} not found")
        continue
    body = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "think": think,
        "keep_alive": "2m",
        "options": {"temperature": 0.7, "top_p": 0.8, "num_predict": 700, "num_ctx": 8192},
    }
    if images:
        body["images"] = images
    answered += run(name, body)
    screen.info(" ".join(str(x) for x in ["   ps:", ps()]))
screen.info(" ".join(str(x) for x in ["ps after:", ps()]))
if not answered:
    raise SystemExit("every case failed: the model did not answer")
