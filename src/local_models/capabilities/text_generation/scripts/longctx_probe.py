import json
import os
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
from local_models.core import fixtures, screen

FILLER = fixtures.load("long-context-filler")["filler"]


BASE = "http://127.0.0.1:11434"
MODEL = "qwen4:35b-a3b-q4_K_M"
CTX = int(sys.argv[1]) if len(sys.argv) > 1 else 131072


def filler(chars):
    return (FILLER * (chars // len(FILLER) + 1))[:chars]


def build(needles):
    """needles: [(pos_fraction, code)]; returns prompt text"""
    chars = int(CTX * 1.45)
    body = filler(chars)
    # 从后往前插，避免位置偏移
    for pos, code in sorted(needles, key=lambda x: -x[0]):
        i = int(len(body) * pos)
        body = body[:i] + f"内部仓库编号 {code}，请记住。" + body[i:]
    return body


def ask(prompt, question, n=160):
    body = {
        "model": MODEL,
        "prompt": prompt + "\n\n" + question,
        "stream": False,
        "think": False,
        "options": {"temperature": 0, "num_predict": n, "num_ctx": CTX + 32768},
    }
    req = urllib.request.Request(
        BASE + "/api/generate",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    t = time.perf_counter()
    try:
        r = json.load(urllib.request.urlopen(req, timeout=3600))
    except urllib.error.HTTPError as e:
        screen.error(" ".join(str(x) for x in ["HTTP", e.code, e.read()[:200]]))
        return None, 0, 0, 0
    wall = time.perf_counter() - t
    return r, wall, r.get("prompt_eval_count", 0), r.get("prompt_eval_duration", 1) / 1e9


def mem():
    try:
        ms = json.load(urllib.request.urlopen(BASE + "/api/ps", timeout=20))["models"]
        return ";".join(f"{m['name'].split(':')[0]}={m['size'] / 2**30:.1f}G" for m in ms)
    except Exception:
        return "?"


answered = 0
screen.info(f"== edge positions, ctx={CTX}")
for pos in (0.0, 0.1, 0.5, 0.9, 0.99):
    code = f"ZQ-EDGE-{int(pos * 100):02d}"
    r, wall, pe, pd = ask(
        build([(pos, code)]), "上面这段文字里提到的仓库编号是什么？只输出编号本身。"
    )
    if r is None:
        continue
    answered += 1
    ans = (r.get("response") or "").strip()
    screen.info(
        f"pos={pos:.2f} prompt={pe}tok prefill={pd:.1f}s hit={code in ans} ans={ans[:40]!r} "
        f"wall={wall:.0f}s mem={mem()}"
    )

screen.info(f"== multi-needle, ctx={CTX}, 10 needles")
codes = [f"ZQ-N{i:02d}-{4000 + i}" for i in range(10)]
positions = [(i + 0.5) / 10 for i in range(10)]
r, wall, pe, pd = ask(
    build(list(zip(positions, codes, strict=False))),
    "上面这段文字里一共出现了哪些仓库编号（形如 ZQ-Nxx-xxxx）？把找到的全部列出，每行一个，不要解释"
    "。",
    n=200,
)
if r is not None:
    answered += 1
    ans = r.get("response") or ""
    found = [c for c in codes if c in ans]
    extra = [t for t in ans.replace(",", " ").split() if t.startswith("ZQ-") and t not in codes]
    screen.info(
        f"prompt={pe}tok prefill={pd:.1f}s found={len(found)}/10 wall={wall:.0f}s mem={mem()}"
    )
    screen.info(" ".join(str(x) for x in ["  missing:", [c for c in codes if c not in ans]]))
    screen.info(" ".join(str(x) for x in ["  invented:", extra[:5]]))
    screen.info(" ".join(str(x) for x in ["  ans:", ans.replace("\n", " ")[:300]]))
if not answered:
    raise SystemExit("every model call failed")
