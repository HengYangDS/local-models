from paths import LOOSE
import base64, json, sys, time, urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:11435"
MODEL = sys.argv[2] if len(sys.argv) > 2 else "qwen4:35b-a3b-q4_K_M"

def post(path, payload):
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=3600))

def get(path):
    return json.load(urllib.request.urlopen(BASE + path, timeout=30))

def ps():
    ms = get("/api/ps")["models"]
    return "; ".join(f"{m['name']} resident={m['size']/2**30:.1f}GiB vram={m.get('size_vram',0)/2**30:.1f}GiB ctx={m.get('context_length')}" for m in ms) or "none"

def run(name, body):
    t0 = time.time()
    try:
        r = post("/api/generate", body)
    except Exception as e:
        print(f"{name}: ERROR {e}"); return
    wall = time.time() - t0
    ev, ed = r.get("eval_count", 0), r.get("eval_duration", 1) / 1e9
    pe, pd = r.get("prompt_eval_count", 0), r.get("prompt_eval_duration", 1) / 1e9
    out = (r.get("response") or "").replace("\n", " ")
    print(f"{name}: load={r.get('load_duration',0)/1e9:.1f}s prompt={pe}tok/{pd:.2f}s "
          f"gen={ev}tok/{ed:.2f}s = {ev/ed if ed else 0:.1f} tok/s wall={wall:.1f}s")
    print("   >>", out[:200])
    think = r.get("thinking") or ""
    if think: print(f"   [thinking {len(think)} chars]")

img = base64.b64encode(open(str(LOOSE / "vision-test.png"), "rb").read()).decode()

cases = [
    ("zh-short", "用一句话解释什么是混合专家模型（MoE）。", False, None),
    ("math", "3 的 7 次方是多少？请逐步计算，并说明 3 的 100 次方的个位数字。", True, None),
    ("code", "用 Python 写一个函数 chunk(lst, n)，把列表按每 n 个切块，处理后置空 n<=0 与空列表的情况。", False, None),
    ("vision", "描述这张图：标题是什么、有几根柱子、每根柱子的标签和数值分别是多少？", False, [img]),
]
for name, prompt, think, images in cases:
    body = {"model": MODEL, "prompt": prompt, "stream": False, "think": think, "keep_alive": "2m",
            "options": {"temperature": 0.7, "top_p": 0.8, "num_predict": 700, "num_ctx": 8192}}
    if images: body["images"] = images
    run(name, body)
    print("   ps:", ps())
print("ps after:", ps())
