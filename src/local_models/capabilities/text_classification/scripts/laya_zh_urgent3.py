import os
import statistics
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
from laya_apple import Laya

from local_models.core import fixtures, screen

_fixture = fixtures.load("zh-urgency")
CRIT, ITEMS = _fixture["criteria"], _fixture["items"]

LABELS = list(CRIT)


def run(mid):
    m = Laya.from_pretrained(mid, device="gpu")
    rows, lat = [], []
    for text, gold in ITEMS:
        t = time.perf_counter()
        r = m.predict(
            context=text,
            questions={
                "when": {
                    "type": "choice",
                    "instructions": "用户希望什么时候处理或答复？",
                    "criteria": CRIT,
                }
            },
        )
        lat.append((time.perf_counter() - t) * 1000)
        a = r.to_dict()["answers"]["when"]
        rows.append((text, gold, a["choice"], a.get("answer_confidence", a.get("confidence"))))
    return rows, lat


def report(mid, rows, lat):
    ok = sum(1 for r in rows if r[1] == r[2])
    s = sorted(lat)
    screen.info(
        f"\n=== {mid}  3-way acc={ok}/{len(rows)}={ok / len(rows):.1%}  "
        f"p50={s[len(s) // 2]:.0f}ms p95={s[int(len(s) * 0.95)]:.0f}ms"
    )
    per = defaultdict(lambda: [0, 0])
    for _, gold, pred, _ in rows:
        per[gold][1] += 1
        per[gold][0] += gold == pred
    for k in LABELS:
        screen.info(f"  {k}: {per[k][0]}/{per[k][1]}")
    conf = defaultdict(int)
    for _, gold, pred, _ in rows:
        conf[(gold, pred)] += 1
    screen.info("  confusion (gold -> pred):")
    for g in LABELS:
        line = [f"{p}:{conf[(g, p)]}" for p in LABELS if conf[(g, p)]]
        screen.info(f"   {g} -> " + ", ".join(line))
    mc = statistics.mean([c for _, g, p, c in rows if g == p] or [0])
    mw = statistics.mean([c for _, g, p, c in rows if g != p] or [0])
    screen.info(f"  conf correct={mc:.2f} wrong={mw:.2f}")


for mid in sys.argv[1:]:
    rows, lat = run(mid)
    report(mid, rows, lat)
