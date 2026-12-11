from paths import BENCH
import ast, sys, time
B = "/Users/yheng/.cache/huggingface/hub/models--jinaai--jina-reranker-v3.5-mlx/snapshots/3dd4ac901ccdcac85abe3815df0a0aaaf44e4a21"
sys.path.insert(0, B)
import os; os.chdir(B)
from rerank import MLXReranker

_src = open(str(BENCH / "embed_eval.py")).read()
def lit(name):
    for n in ast.parse(_src).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == name:
            return ast.literal_eval(n.value)
PASSAGES = lit("PASSAGES"); QUERIES = lit("QUERIES")

t0 = time.perf_counter()
r = MLXReranker()
print(f"load {time.perf_counter()-t0:.1f}s")

docs = [p for _, p in PASSAGES]
ids = [i for i, _ in PASSAGES]
hits = 0; lat = []; misses = []
for qid, q, gold in QUERIES:
    t = time.perf_counter()
    res = r.rerank(q, docs)
    lat.append(time.perf_counter() - t)
    top = res[0]["document"] if isinstance(res[0], dict) else res[0]
    pred = ids[docs.index(top)]
    hits += pred == gold
    if pred != gold: misses.append((q, gold, pred))
s = sorted(lat)
print(f"rerank@1 = {hits}/{len(QUERIES)} = {hits/len(QUERIES):.0%}  p50={s[len(s)//2]*1000:.0f}ms p95={s[int(len(s)*.95)]*1000:.0f}ms")
for m in misses: print("  miss:", m)
