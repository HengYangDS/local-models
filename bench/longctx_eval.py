import json, sys, time, urllib.error, urllib.request

BASE = "http://127.0.0.1:11434"
MODEL = "qwen4:35b-a3b-q4_K_M"
NEEDLE = "内部仓库编号是 ZQ-4821，请记住它。"
QUESTION = "上面这段文字里提到的仓库编号是什么？只输出编号本身。"

FILLER = (
 "杭州的秋天来得比北方晚，九月的西湖边仍然有桂花香。"
 "公司今年的重点是稳定交付，每个季度都会复盘流程中的浪费环节。"
 "仓库管理需要记录入库时间、批次和温度，任何异常都要当班登记。"
 "客服团队每天处理大约两千个工单，其中三成与物流有关。"
 "系统把订单分成待付款、待发货、已发货、已完成四个状态。"
)

def build(ctx_tokens):
    # 中文约 1 token/字；按字数铺满，再在正中插入密钥
    n = int(ctx_tokens * 1.55)
    reps = max(1, n // len(FILLER))
    body = (FILLER * reps)[:n]
    mid = len(body) // 2
    return body[:mid] + NEEDLE + body[mid:]

def run(ctx):
    text = build(ctx)
    prompt = text + "\n\n" + QUESTION
    body = {"model": MODEL, "prompt": prompt, "stream": False, "think": False,
            "options": {"temperature": 0, "num_predict": 24, "num_ctx": ctx + 16384}}
    req = urllib.request.Request(BASE + "/api/generate", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    t = time.perf_counter()
    try:
        r = json.load(urllib.request.urlopen(req, timeout=3600))
    except urllib.error.HTTPError as e:
        print(f"ctx={ctx}: HTTP {e.code} {e.read()[:300]!r}")
        return
    wall = time.perf_counter() - t
    pe = r.get("prompt_eval_count", 0); pd = r.get("prompt_eval_duration", 1) / 1e9
    ev = r.get("eval_count", 0); ed = r.get("eval_duration", 1) / 1e9
    ans = (r.get("response") or "").strip()
    try:
        ps = json.load(urllib.request.urlopen(BASE + "/api/ps", timeout=20))["models"]
        mem = "; ".join(f"{m['name']}={m['size']/2**30:.1f}GiB" for m in ps)
    except Exception:
        mem = "?"
    print(f"ctx={ctx}: actual_prompt={pe}tok prefill={pd:.1f}s ({pe/pd if pd else 0:.0f} tok/s) "
          f"gen={ev}tok/{ed:.2f}s answer={ans[:40]!r} hit={'ZQ-4821' in ans} wall={wall:.1f}s mem={mem}")

for c in [int(x) for x in sys.argv[1:]]:
    run(c)
