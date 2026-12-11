from paths import BENCH
import ast, json, time, urllib.request
from collections import Counter

_src = open(str(BENCH / "laya_zh_eval_desc.py")).read()
trees = ast.parse(_src).body
def lit(name):
    for n in trees:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == name:
            return ast.literal_eval(n.value)
ITEMS = lit("INTENT_ITEMS"); CRIT = lit("CRITERIA")
LABELS = list(CRIT)

BASE = "http://127.0.0.1:11434"; MODEL = "qwen4:35b-a3b-q4_K_M"
def gen(prompt, n=12):
    req = urllib.request.Request(BASE + "/api/generate", data=json.dumps({
        "model": MODEL, "prompt": prompt, "stream": False, "think": False,
        "options": {"temperature": 0, "num_predict": n}}).encode(),
        headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=300)).get("response", "").strip()

cat = "\n".join(f"- {k}：{v}" for k, v in CRIT.items())
rows, lat = [], []
for text, gold in ITEMS:
    p = ("把用户的话归到下面八类之一。只输出类别名，不要解释，不要输出别的字。\n"
         f"类别：\n{cat}\n用户：{text}\n类别：")
    t = time.perf_counter()
    out = gen(p)
    lat.append(time.perf_counter() - t)
    pred = next((l for l in LABELS if l in out), "?")
    rows.append((text, gold, pred, out[:30]))

ok = sum(1 for r in rows if r[1] == r[2])
s = sorted(lat)
print(f"qwen4 intent acc={ok}/{len(rows)}={ok/len(rows):.0%} p50={s[len(s)//2]:.2f}s p95={s[int(len(s)*.95)]:.2f}s")
print("errors:", Counter((g, p) for _, g, p, _ in rows if g != p))
for t, g, p, raw in rows:
    if g != p: print(f"  x {t} gold={g} pred={p} raw={raw!r}")
