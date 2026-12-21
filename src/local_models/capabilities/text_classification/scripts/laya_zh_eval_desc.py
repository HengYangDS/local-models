import os
import statistics
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
from laya_apple import Laya

from local_models.core import fixtures, screen

_fixture = fixtures.load("zh-intent")
CRITERIA, INTENT_ITEMS = _fixture["criteria"], _fixture["items"]


def load(mid):
    return Laya.from_pretrained(mid, device="gpu")


def run(mid):
    t0 = time.time()
    m = load(mid)
    rows = []
    for text, gold in INTENT_ITEMS:
        t = time.perf_counter()
        r = m.predict(
            context=text,
            questions={
                "intent": {
                    "type": "choice",
                    "instructions": "用户这句话属于哪一类诉求？",
                    "criteria": CRITERIA,
                }
            },
        )
        ms = (time.perf_counter() - t) * 1000
        a = r.to_dict()["answers"]["intent"]
        rows.append((text, gold, a["choice"], a.get("answer_confidence", a.get("confidence")), ms))
    return rows, time.time() - t0


def report(mid, rows, wall):
    screen.info(f"\n=== {mid}  wall={wall:.1f}s  items={len(rows)}")
    ok = sum(1 for r in rows if r[1] == r[2])
    lat = sorted(r[4] for r in rows)
    mc = statistics.mean([r[3] for r in rows if r[1] == r[2]] or [0])
    mw = statistics.mean([r[3] for r in rows if r[1] != r[2]] or [0])
    screen.info(
        f"intent: acc={ok}/{len(rows)}={ok / len(rows):.1%}  p50={lat[len(lat) // 2]:.0f}ms "
        f"p95={lat[int(len(lat) * 0.95)]:.0f}ms  conf(correct)={mc:.2f} conf(wrong)={mw:.2f}"
    )
    from collections import Counter

    miss = Counter(r[1] for r in rows if r[1] != r[2])
    screen.info(" ".join(str(x) for x in ["  missed gold classes:", dict(miss)]))
    for r in rows:
        if r[1] != r[2]:
            screen.info(f"   x {r[0]}  gold={r[1]} pred={r[2]} conf={r[3]:.2f}")


if __name__ == "__main__":
    for mid in sys.argv[1:]:
        rows, wall = run(mid)
        report(mid, rows, wall)
