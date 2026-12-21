import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import json
import time
import urllib.request
from collections import Counter

from local_models.core import fixtures, screen

ITEMS = fixtures.load("zh-urgency")["items"]

BASE = "http://127.0.0.1:11434"
MODEL = "qwen4:35b-a3b-q4_K_M"
LABELS = ["今天或立即", "本周内", "不着急"]


def post(p, d):
    req = urllib.request.Request(
        BASE + p, data=json.dumps(d).encode(), headers={"Content-Type": "application/json"}
    )
    return json.load(urllib.request.urlopen(req, timeout=300))


ok = 0
lat = []
rows = []
for text, gold in ITEMS:
    prompt = (
        "判断用户希望什么时候处理或答复。只输出一个标签，不要解释。\n"
        f"标签：{'、'.join(LABELS)}\n用户：{text}\n标签："
    )
    t = time.perf_counter()
    r = post(
        "/api/generate",
        {
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "think": False,
            "options": {"temperature": 0, "num_predict": 12, "num_ctx": 8192},
        },
    )
    lat.append(time.perf_counter() - t)
    out = (r.get("response") or "").strip()
    pred = next((label for label in LABELS if label in out), "?")
    rows.append((text, gold, pred))
    ok += pred == gold
s = sorted(lat)
screen.info(
    f"qwen4 3-way acc={ok}/{len(rows)}={ok / len(rows):.0%} p50={s[len(s) // 2]:.2f}s "
    f"p95={s[int(len(s) * 0.95)]:.2f}s"
)
screen.info(" ".join(str(x) for x in ["errors:", Counter(((g, p) for _, g, p in rows if g != p))]))
for t, g, p in rows:
    if g != p:
        screen.info(f"  x {t} gold={g} pred={p}")
