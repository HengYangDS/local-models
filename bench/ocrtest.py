import base64, json, time, urllib.request
BASE="http://127.0.0.1:11434"; MODEL="qwen4:35b-a3b-q4_K_M"
img = base64.b64encode(open("ocr-page.png","rb").read()).decode()
prompt = ("把这张文档图片转成 Markdown。忠实保留标题、正文段落、表格（用 Markdown 表格）和公式。"
          "不要解释，只输出转换结果。")
body={"model":MODEL,"prompt":prompt,"images":[img],"stream":False,"think":False,
      "options":{"temperature":0,"num_predict":900}}
req=urllib.request.Request(BASE+"/api/generate",data=json.dumps(body).encode(),
                           headers={"Content-Type":"application/json"})
t=time.perf_counter()
r=json.load(urllib.request.urlopen(req,timeout=900))
el=time.perf_counter()-t
out=(r.get("response") or "").strip()
open("ocr-out.md","w").write(out)
print(f"elapsed {el:.1f}s prompt={r.get('prompt_eval_count')}tok gen={r.get('eval_count')}tok")
print(out[:1200])
