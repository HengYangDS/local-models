import base64, json, time, urllib.request
BASE="http://127.0.0.1:11434"; MODEL="qwen4:35b-a3b-q4_K_M"
def b64(p): return base64.b64encode(open(p,"rb").read()).decode()
def ask(prompt, imgs, n=300):
    body={"model":MODEL,"prompt":prompt,"images":[b64(p) for p in imgs],"stream":False,
          "think":False,"options":{"temperature":0,"num_predict":n}}
    req=urllib.request.Request(BASE+"/api/generate",data=json.dumps(body).encode(),
                               headers={"Content-Type":"application/json"})
    t=time.perf_counter()
    r=json.load(urllib.request.urlopen(req,timeout=900))
    return (r.get("response") or "").strip(), time.perf_counter()-t

print("== 视频 A：6 秒，红方块从左向右移动；给首尾两帧")
a,_=ask("这是同一个视频的第 1 帧和第 2 帧。方块在这段时间里往哪个方向移动？"
        "只回答：向左、向右、向上、向下 之一，再补一句依据。",
        ["vfr/a1.png","vfr/a2.png"])
print(a[:300]); print()

print("== 视频 B：12 秒，数字依次出现，真实顺序 3 → 1 → 2；按时间顺序给三帧")
b,_=ask("这是同一个视频在 2 秒、6 秒、10 秒时的三帧，按时间顺序给出。"
        "三个画面里的数字按出现先后是什么顺序？只输出三个数字，用箭头连接。",
        ["vfr/b_2.png","vfr/b_6.png","vfr/b_10.png"])
print(b[:300])
