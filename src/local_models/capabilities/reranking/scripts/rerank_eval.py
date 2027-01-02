"""Rerank each query's candidates and report recall@1, on the clean set or with hard negatives.

Two sets, both from fixtures/zh-passages.json:

- Clean (default): the 20 passages against their 20 queries. The reranker sees every passage.
- Hard (`--hard`): the 20 passages plus the 182 near misses. Candidates per query are the top 20
  by cosine similarity to an embedding through Ollama (default qwen3-embedding:0.6b, `--embed` to
  choose another one), so the reranker has to recover the gold passage from a shortlist its own
  vocabulary tricked the embedder on. On this set recall@1 and recall@5 are reported for the
  embedding's own shortlist and after reranking. `--instruct` writes the task instruction into
  each query in the qwen3-embedding form `Instruct: <task>\\nQuery:<question>`.

The reranker is jina-reranker-v3.5-mlx by default; `--reranker mmarco` scores the same candidates
with mmarco-minilm-l12 (`cross-encoder/mmarco-mMiniLMv2-L12-H384-v1`), the cross-encoder Hindsight
uses, loaded with transformers on CPU. Both snapshots come from the catalog. The jina snapshot
ships the `rerank` module beside the weights, so its directory joins sys.path and becomes the
working directory for loading.

Run it with an interpreter that has both `mlx` and `mlx_lm`; on this host that is the
hindsight-embed uv tool's python, the catalog runtime `hindsight-embed`. The default `python3` has
no `mlx`, and the mlx-vlm tool's python has no `mlx_lm`; either fails at import.
"""

import argparse
import json
import math
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
from local_models.core import catalog, fixtures, screen

_fixture = fixtures.load("zh-passages")
PASSAGES, QUERIES, DISTRACT = _fixture["passages"], _fixture["queries"], _fixture["distractors"]

RERANKERS = {"jina": "jina-reranker-v3-5", "mmarco": "mmarco-minilm-l12"}
OLLAMA = "http://127.0.0.1:11434"
EMBED_MODEL = "qwen3-embedding:0.6b"
TASK = "Given a web search query, retrieve relevant passages that answer the query"
TOP = 20


def embed(texts, model):
    body = {"model": model, "input": texts}
    req = urllib.request.Request(
        OLLAMA + "/api/embed",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    return json.load(urllib.request.urlopen(req, timeout=900))["embeddings"]


def cos(a, b):
    return sum(x * y for x, y in zip(a, b, strict=False)) / (
        math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    )


def candidates(hard, model, instruct):
    """Per query: (candidate docs, candidate ids, gold id)."""
    if not hard:
        docs = [p for _, p in PASSAGES]
        ids = [i for i, _ in PASSAGES]
        return [(docs, ids, gold) for _, _, gold in QUERIES]
    docs = [p for _, p in PASSAGES] + DISTRACT
    ids = [i for i, _ in PASSAGES] + [f"d{j:03d}" for j in range(len(DISTRACT))]
    t = time.perf_counter()
    de = embed(docs, model)
    screen.info(f"embed {len(docs)} docs in {time.perf_counter() - t:.1f}s")
    out = []
    for _, q, gold in QUERIES:
        qv = embed([f"Instruct: {TASK}\nQuery:{q}" if instruct else q], model)[0]
        top = sorted(range(len(docs)), key=lambda i: cos(qv, de[i]), reverse=True)[:TOP]
        out.append(([docs[i] for i in top], [ids[i] for i in top], gold))
    return out


def by_score(scores, docs):
    """The docs from the highest score down; a tie keeps the original order."""
    return [docs[i] for i in sorted(range(len(docs)), key=lambda i: -scores[i])]


def cross_scores(tokenizer, network, query, docs, batch=16):
    """One logit per (query, doc) pair from a transformers sequence classifier, in doc order."""
    import torch

    scores = []
    for start in range(0, len(docs), batch):
        chunk = docs[start : start + batch]
        enc = tokenizer(
            [query] * len(chunk),
            chunk,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors="pt",
        )
        with torch.no_grad():
            scores.extend(network(**enc).logits.squeeze(-1).tolist())
    return scores


def load_reranker(name):
    """A rerank(query, docs) returning the docs in ranked order, for the named reranker."""
    model = catalog.load().models[RERANKERS[name]]
    snapshot = model.snapshot()
    if not snapshot.is_dir():
        raise SystemExit(f"{model.id} snapshot not found at {snapshot}")
    if name == "jina":
        sys.path.insert(0, str(snapshot))
        os.chdir(snapshot)
        from rerank import MLXReranker

        return MLXReranker().rerank
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(str(snapshot))
    network = AutoModelForSequenceClassification.from_pretrained(str(snapshot)).eval()

    return lambda query, docs: by_score(cross_scores(tokenizer, network, query, docs), docs)


def parser():
    p = argparse.ArgumentParser()
    p.add_argument(
        "--hard", action="store_true", help="202-passage corpus; rerank the embedder's top 20"
    )
    p.add_argument("--embed", default=EMBED_MODEL, help="Ollama embedding model for --hard")
    p.add_argument(
        "--instruct", action="store_true", help="write the task instruction into the query"
    )
    p.add_argument(
        "--reranker",
        choices=sorted(RERANKERS),
        default="jina",
        help="jina (default) or mmarco, the cross-encoder Hindsight uses",
    )
    return p


def main():
    args = parser().parse_args()
    screen.info(f"embed model {args.embed} instruct {args.instruct} reranker {args.reranker}")
    t0 = time.perf_counter()
    rerank = load_reranker(args.reranker)
    screen.info(f"load {time.perf_counter() - t0:.1f}s")

    sets = candidates(args.hard, args.embed, args.instruct)
    hits1 = hits5 = 0
    embed1 = embed5 = 0
    lat = []
    misses = []
    for (docs, ids, gold), (_, q, _) in zip(sets, QUERIES, strict=False):
        t = time.perf_counter()
        res = rerank(q, docs)
        lat.append(time.perf_counter() - t)
        order = [docs.index(x["document"]) if isinstance(x, dict) else docs.index(x) for x in res]
        ranked = [ids[o] for o in order]
        hits1 += ranked[0] == gold
        hits5 += gold in ranked[:5]
        embed1 += ids[0] == gold
        embed5 += gold in ids[:5]
        if ranked[0] != gold:
            misses.append((q, gold, ranked[0]))
    n = len(QUERIES)
    s = sorted(lat)
    if args.hard:
        screen.info(
            f"embed@1 = {embed1}/{n} = {embed1 / n:.0%}  embed@5 = {embed5}/{n} = {embed5 / n:.0%}"
        )
    screen.info(
        f"rerank@1 = {hits1}/{n} = {hits1 / n:.0%}"
        + (f"  rerank@5 = {hits5}/{n} = {hits5 / n:.0%}" if args.hard else "")
        + f"  p50={s[len(s) // 2] * 1000:.0f}ms p95={s[int(len(s) * 0.95)] * 1000:.0f}ms"
    )
    for m in misses:
        screen.info(" ".join(str(x) for x in ["  miss:", m]))


if __name__ == "__main__":
    main()
