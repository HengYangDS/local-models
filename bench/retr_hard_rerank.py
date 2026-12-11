from paths import BENCH, LOOSE
import ast, json, os, sys, time
B="/Users/yheng/.cache/huggingface/hub/models--jinaai--jina-reranker-v3.5-mlx/snapshots/3dd4ac901ccdcac85abe3815df0a0aaaf44e4a21"
sys.path.insert(0,B); os.chdir(B)
from rerank import MLXReranker

D=json.load(open(str(LOOSE / "retr_hard.json")))
src=open(str(BENCH / "embed_eval.py")).read()
QUERIES=[ast.literal_eval(x.value) for x in ast.parse(src).body
         if isinstance(x,ast.Assign) and getattr(x.targets[0],"id","")=="QUERIES"][0]
idx={k:i for i,k in enumerate(D["ids"])}

r=MLXReranker()
hits1=0; hits5=0; lat=[]
for (qid,q,gold), top in zip(QUERIES, D["top20"]):
    cands=[D["docs"][idx[i]] for i in top]
    t=time.perf_counter(); res=r.rerank(q,cands); lat.append(time.perf_counter()-t)
    order=[cands.index(x["document"]) if isinstance(x,dict) else cands.index(x) for x in res]
    ranked=[top[o] for o in order]
    hits1 += ranked[0]==gold
    hits5 += gold in ranked[:5]
s=sorted(lat)
print(f"rerank on top20: recall@1={hits1}/20={hits1/20:.0%} recall@5={hits5}/20={hits5/20:.0%} p50={s[len(s)//2]*1000:.0f}ms")
