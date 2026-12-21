import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import json
import time
import urllib.request
from collections import Counter

from local_models.core import fixtures, screen

_fixture = fixtures.load("zh-intent")
CRIT, ITEMS = _fixture["criteria"], _fixture["items"]

LABELS = list(CRIT)

BASE = "http://127.0.0.1:11434"
MODEL = "qwen4:35b-a3b-q4_K_M"


def gen(prompt, n=12):
    req = urllib.request.Request(
        BASE + "/api/generate",
        data=json.dumps(
            {
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "think": False,
                "options": {"temperature": 0, "num_predict": n, "num_ctx": 8192},
            }
        ).encode(),
        headers={"Content-Type": "application/json"},
    )
    return json.load(urllib.request.urlopen(req, timeout=300)).get("response", "").strip()


cat = "\n".join(f"- {k}：{v}" for k, v in CRIT.items())
rows, lat = [], []
for text, gold in ITEMS:
    p = (
        "把用户的话归到下面八类之一。只输出类别名，不要解释，不要输出别的字。\n"
        f"类别：\n{cat}\n用户：{text}\n类别："
    )
    t = time.perf_counter()
    out = gen(p)
    lat.append(time.perf_counter() - t)
    pred = next((label for label in LABELS if label in out), "?")
    rows.append((text, gold, pred, out[:30]))

ok = sum(1 for r in rows if r[1] == r[2])
s = sorted(lat)
screen.info(
    f"qwen4 intent acc={ok}/{len(rows)}={ok / len(rows):.0%} p50={s[len(s) // 2]:.2f}s "
    f"p95={s[int(len(s) * 0.95)]:.2f}s"
)
screen.info(
    " ".join(str(x) for x in ["errors:", Counter(((g, p) for _, g, p, _ in rows if g != p))])
)
for t, g, p, raw in rows:
    if g != p:
        screen.info(f"  x {t} gold={g} pred={p} raw={raw!r}")
