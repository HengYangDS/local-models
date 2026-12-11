import sys, time, statistics
from collections import Counter, defaultdict
from laya_apple import Laya

LABELS = ["今天或立即", "本周内", "不着急"]
CRIT = {
 "今天或立即": "要求今天之内、马上、立刻、现在就处理或答复，下班前要结果",
 "本周内": "要求本周内、明天、后天、这两天、尽快处理，但没有要求今天",
 "不着急": "没有时间要求，下周、下个月、有空再说、慢慢来、先放着",
}

ITEMS = [
 ("我现在就要，能不能马上处理", "今天或立即"),
 ("今天之内必须给我答复", "今天或立即"),
 ("立刻退款，不然我就投诉", "今天或立即"),
 ("能不能在这个小时内回复", "今天或立即"),
 ("马上给我转人工", "今天或立即"),
 ("今晚之前要结果", "今天或立即"),
 ("请立即停止发货", "今天或立即"),
 ("现在就给我查", "今天或立即"),
 ("今天下班前给个说法", "今天或立即"),
 ("越快越好", "今天或立即"),
 ("尽快，明天之前也行", "本周内"),
 ("这周内帮我处理掉", "本周内"),
 ("明天上午回复我", "本周内"),
 ("这两天有空看一下", "本周内"),
 ("本周给我一个方案", "本周内"),
 ("周三之前能确认吗", "本周内"),
 ("明天给我打电话", "本周内"),
 ("这周哪天都行，你来安排", "本周内"),
 ("后天之前要结果", "本周内"),
 ("本周内完成就可以", "本周内"),
 ("不急，什么时候都行", "不着急"),
 ("有空的时候帮我看一下", "不着急"),
 ("下个月再处理也没关系", "不着急"),
 ("过几天我再来问", "不着急"),
 ("什么时候都行，先排着", "不着急"),
 ("不着急，你慢慢来", "不着急"),
 ("下周再联系我", "不着急"),
 ("下个月再说吧", "不着急"),
 ("过几天我再来看", "不着急"),
 ("不急，先放着", "不着急"),
]

def run(mid):
    m = Laya.from_pretrained(mid, device="gpu")
    rows, lat = [], []
    for text, gold in ITEMS:
        t = time.perf_counter()
        r = m.predict(context=text, questions={"when": {"type": "choice",
            "instructions": "用户希望什么时候处理或答复？", "criteria": CRIT}})
        lat.append((time.perf_counter() - t) * 1000)
        a = r.to_dict()["answers"]["when"]
        rows.append((text, gold, a["choice"], a.get("answer_confidence", a.get("confidence"))))
    return rows, lat

def report(mid, rows, lat):
    ok = sum(1 for r in rows if r[1] == r[2])
    s = sorted(lat)
    print(f"\n=== {mid}  3-way acc={ok}/{len(rows)}={ok/len(rows):.1%}  p50={s[len(s)//2]:.0f}ms p95={s[int(len(s)*.95)]:.0f}ms")
    per = defaultdict(lambda: [0, 0])
    for _, gold, pred, _ in rows:
        per[gold][1] += 1; per[gold][0] += (gold == pred)
    for k in LABELS: print(f"  {k}: {per[k][0]}/{per[k][1]}")
    conf = defaultdict(int)
    for _, gold, pred, _ in rows: conf[(gold, pred)] += 1
    print("  confusion (gold -> pred):")
    for g in LABELS:
        line = [f"{p}:{conf[(g,p)]}" for p in LABELS if conf[(g,p)]]
        print(f"   {g} -> " + ", ".join(line))
    mc = statistics.mean([c for _,g,p,c in rows if g == p] or [0])
    mw = statistics.mean([c for _,g,p,c in rows if g != p] or [0])
    print(f"  conf correct={mc:.2f} wrong={mw:.2f}")

for mid in sys.argv[1:]:
    rows, lat = run(mid)
    report(mid, rows, lat)
