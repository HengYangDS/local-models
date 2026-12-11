import json, sys, time, urllib.error, urllib.request

BASE = "http://127.0.0.1:11434"
MODEL = "qwen4:35b-a3b-q4_K_M"
CTX = int(sys.argv[1]) if len(sys.argv) > 1 else 131072

FILLER = (
 "杭州的秋天来得比北方晚，九月的西湖边仍然有桂花香。"
 "公司今年的重点是稳定交付，每个季度都会复盘流程中的浪费环节。"
 "仓库管理需要记录入库时间、批次和温度，任何异常都要当班登记。"
 "客服团队每天处理大约两千个工单，其中三成与物流有关。"
 "系统把订单分成待付款、待发货、已发货、已完成四个状态。"
)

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
    body = {"model": MODEL, "prompt": prompt + "\n\n" + question, "stream": False, "think": False,
            "options": {"temperature": 0, "num_predict": n, "num_ctx": CTX + 32768}}
    req = urllib.request.Request(BASE + "/api/generate", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    t = time.perf_counter()
    try:
        r = json.load(urllib.request.urlopen(req, timeout=3600))
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read()[:200]); return None, 0, 0, 0
    wall = time.perf_counter() - t
    return r, wall, r.get("prompt_eval_count", 0), r.get("prompt_eval_duration", 1) / 1e9

def mem():
    try:
        ms = json.load(urllib.request.urlopen(BASE + "/api/ps", timeout=20))["models"]
        return ";".join(f"{m['name'].split(':')[0]}={m['size']/2**30:.1f}G" for m in ms)
    except Exception:
        return "?"

print(f"== edge positions, ctx={CTX}", flush=True)
for pos in (0.0, 0.1, 0.5, 0.9, 0.99):
    code = "ZQ-EDGE-%02d" % int(pos * 100)
    r, wall, pe, pd = ask(build([(pos, code)]),
                          "上面这段文字里提到的仓库编号是什么？只输出编号本身。")
    if r is None: continue
    ans = (r.get("response") or "").strip()
    print(f"pos={pos:.2f} prompt={pe}tok prefill={pd:.1f}s hit={code in ans} "
          f"ans={ans[:40]!r} wall={wall:.0f}s mem={mem()}")

print(f"== multi-needle, ctx={CTX}, 10 needles", flush=True)
codes = [f"ZQ-N{i:02d}-{4000+i}" for i in range(10)]
positions = [(i + 0.5) / 10 for i in range(10)]
r, wall, pe, pd = ask(build(list(zip(positions, codes))),
                      "上面这段文字里一共出现了哪些仓库编号（形如 ZQ-Nxx-xxxx）？把找到的全部列出，每行一个，不要解释。", n=200)
if r is not None:
    ans = r.get("response") or ""
    found = [c for c in codes if c in ans]
    extra = [t for t in ans.replace(",", " ").split() if t.startswith("ZQ-") and t not in codes]
    print(f"prompt={pe}tok prefill={pd:.1f}s found={len(found)}/10 wall={wall:.0f}s mem={mem()}")
    print("  missing:", [c for c in codes if c not in ans])
    print("  invented:", extra[:5])
    print("  ans:", ans.replace("\n", " ")[:300])
