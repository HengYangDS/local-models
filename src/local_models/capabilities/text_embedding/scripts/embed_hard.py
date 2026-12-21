"""Retest the text embedding choice on hard Chinese retrieval.

Two sets, run back to back for every model on one ticket:

- Long tail: 150 queries of C-MTEB T2Reranking (dev split, pinned revision), real Chinese web
  search queries whose candidates include the negatives a search engine retrieved for them.
  Scored two ways: MAP over each query's own candidates (the C-MTEB T2Reranking protocol), and
  retrieval over the pooled candidates of all sampled queries (hit@1, MRR@10, nDCG@10). In the
  pool, another query's candidates count as irrelevant. Sampled rows without a positive passage
  are dropped from scoring (their passages stay in the pool as distractors) and counted in the
  start event; 4 of the 150 had none, found 2026-12-12 when the first run divided by zero.
- Near synonyms: the 20 queries of `fixtures/zh-passages.json` against their 20 passages plus the
  182 distractors there, which share the vocabulary and change the key fact.

Models: qwen3-embedding 0.6b and 8b through Ollama, each with the task instruction written into
the query text (the model's own "Instruct: ...\\nQuery:" form; Ollama ignores an `instruction`
field, verified 2026-12-12) and without it; and multilingual-e5-small, which Hindsight uses for
its memory, with the "query: " and "passage: " prefixes of its model card, mean pooling, on CPU.

Surveyed 2026-12-12: tool-survey found no skill or CLI for this. mteb 2.28.5 runs T2Reranking
but scores each query only against its own candidates, would still need a wrapper for Ollama,
and is a large new install; the per-query MAP below follows its protocol.

Run with the glmocr tool's Python, which has torch, transformers, numpy and huggingface_hub.
GPU work through Ollama, so the full run goes through the host ticket.
"""

import argparse
import hashlib
import json
import os
import statistics
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
from huggingface_hub import hf_hub_download

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
from local_models.core import fixtures, screen
from local_models.core.paths import BUILD, EVIDENCE

_fixture = fixtures.load("zh-passages")
PASSAGES, QUERIES, DISTRACT = _fixture["passages"], _fixture["queries"], _fixture["distractors"]

T2_REPO = "C-MTEB/T2Reranking"
T2_REV = "76631901a18387f85eaa53e5450019b87ad58ef9"
T2_FILE = "data/dev-00000-of-00001-65d96bde8023d9b9.parquet"
E5_REPO = "intfloat/multilingual-e5-small"
E5_REV = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
SAMPLE_SIZE = 150
SAMPLE = BUILD / "runtime" / "work" / "embed-hard" / f"t2-{SAMPLE_SIZE}.jsonl"
OLLAMA = "http://127.0.0.1:11434/api/embed"
TASK = "Given a web search query, retrieve relevant passages that answer the query"
VARIANTS = [
    ("qwen3-embedding:0.6b", "instruct"),
    ("qwen3-embedding:0.6b", "plain"),
    ("qwen3-embedding:8b", "instruct"),
    ("qwen3-embedding:8b", "plain"),
    ("multilingual-e5-small", "prefix"),
]


def log(event: str, **fields) -> None:
    fields.pop("utc", None)
    screen.event(event, **fields)


def long_tail():
    """The sampled T2Reranking queries; the sample is drawn once, by a hash order, with duckdb."""
    if not SAMPLE.exists():
        parquet = hf_hub_download(
            T2_REPO, T2_FILE, repo_type="dataset", revision=T2_REV, local_files_only=True
        )
        SAMPLE.parent.mkdir(parents=True, exist_ok=True)
        sql = (
            f"COPY (SELECT query, positive, negative FROM read_parquet('{parquet}') "
            f"ORDER BY hash(query) LIMIT {SAMPLE_SIZE}) TO '{SAMPLE}' (FORMAT json)"
        )
        subprocess.run(["duckdb", "-c", sql], check=True, capture_output=True)
    rows = [json.loads(line) for line in SAMPLE.read_text().splitlines() if line.strip()]
    return rows, hashlib.sha256(SAMPLE.read_bytes()).hexdigest()


def pool(rows):
    """One deduplicated corpus; per query, its candidate and positive indices."""
    index, corpus, queries = {}, [], []
    for row in rows:
        cands, pos = [], set()
        for label, texts in (("pos", row["positive"]), ("neg", row["negative"])):
            for text in texts:
                text = text if text.strip() else "<empty>"
                if text not in index:
                    index[text] = len(corpus)
                    corpus.append(text)
                i = index[text]
                if i not in cands:
                    cands.append(i)
                if label == "pos":
                    pos.add(i)
        queries.append((row["query"], cands, pos))
    return corpus, queries


def ollama(model, texts, batch=16):
    out = []
    for start in range(0, len(texts), batch):
        body = {
            "model": model,
            "input": texts[start : start + batch],
            "truncate": True,
            "keep_alive": "10m",
            "options": {"num_ctx": 8192},
        }
        req = urllib.request.Request(
            OLLAMA, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}
        )
        out.extend(json.load(urllib.request.urlopen(req, timeout=1800))["embeddings"])
    return normalise(np.asarray(out, dtype=np.float32))


def normalise(m):
    return m / np.linalg.norm(m, axis=1, keepdims=True)


class E5:
    def __init__(self):
        import torch
        from transformers import AutoModel, AutoTokenizer

        # The cached snapshot holds the PyTorch files only, not the ONNX ones, so snapshot_download
        # refuses it offline; take the directory of one cached file instead.
        path = Path(
            hf_hub_download(E5_REPO, "config.json", revision=E5_REV, local_files_only=True)
        ).parent
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(path)
        self.model = AutoModel.from_pretrained(path).eval()

    def __call__(self, texts, batch=32):
        vecs = []
        for start in range(0, len(texts), batch):
            enc = self.tok(
                texts[start : start + batch],
                max_length=512,
                padding=True,
                truncation=True,
                return_tensors="pt",
            )
            with self.torch.inference_mode():
                hidden = self.model(**enc).last_hidden_state
            mask = enc["attention_mask"].unsqueeze(-1).float()
            vecs.append(((hidden * mask).sum(1) / mask.sum(1)).numpy())
        return normalise(np.concatenate(vecs).astype(np.float32))


def encoder(model, mode, e5):
    """(encode queries, encode passages) for one variant."""
    if model == "multilingual-e5-small":
        return (
            lambda qs: e5([f"query: {q}" for q in qs]),
            lambda ps: e5([f"passage: {p}" for p in ps]),
        )
    wrap = (lambda q: f"Instruct: {TASK}\nQuery:{q}") if mode == "instruct" else (lambda q: q)
    return (lambda qs: ollama(model, [wrap(q) for q in qs]), lambda ps: ollama(model, ps))


def average_precision(scores, relevant):
    hits, total = 0, 0.0
    for rank, i in enumerate(np.argsort(-scores), 1):
        if relevant[i]:
            hits += 1
            total += hits / rank
    return total / max(int(relevant.sum()), 1)


def score_long_tail(qv, cv, queries):
    sims = qv @ cv.T
    maps, hit1, mrr, ndcg, first = [], 0, 0.0, 0.0, []
    for row, (_, cands, pos) in zip(sims, queries, strict=False):
        cand = np.array(cands)
        maps.append(average_precision(row[cand], np.array([i in pos for i in cands])))
        top = np.argsort(-row)[:10]
        gains = [1.0 if i in pos else 0.0 for i in top]
        hit1 += int(gains[0])
        rank = next((k for k, g in enumerate(gains, 1) if g), None)
        mrr += 1 / rank if rank else 0.0
        ideal = sum(1 / np.log2(k + 1) for k in range(1, min(len(pos), 10) + 1))
        ndcg += sum(g / np.log2(k + 1) for k, g in enumerate(gains, 1)) / ideal
        first.append(rank)
    n = len(queries)
    return {
        "rerank_map": round(float(np.mean(maps)), 4),
        "pooled_hit1": round(hit1 / n, 4),
        "pooled_mrr10": round(mrr / n, 4),
        "pooled_ndcg10": round(ndcg / n, 4),
        "first_positive_rank": first,
    }


def score_synonyms(qv, dv, golds, ids):
    ranks = []
    for row, gold in zip(qv @ dv.T, golds, strict=False):
        order = [ids[i] for i in np.argsort(-row)]
        ranks.append(order.index(gold) + 1)
    n = len(ranks)
    return {
        "synonym_hit1": round(sum(r == 1 for r in ranks) / n, 4),
        "synonym_mrr": round(sum(1 / r for r in ranks) / n, 4),
        "synonym_ranks": ranks,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--limit", type=int, help="Use only the first N sampled queries (smoke test)."
    )
    parser.add_argument("--models", help="Comma-separated model names to run; default all.")
    args = parser.parse_args()
    wanted = None
    if args.models:
        wanted = {name.strip() for name in args.models.split(",") if name.strip()}
        known = {model for model, _ in VARIANTS}
        unknown = sorted(wanted - known)
        if unknown or not wanted:
            parser.error(f"unknown models {unknown}; choose from {sorted(known)}")

    rows, sample_sha = long_tail()
    rows = rows[: args.limit] if args.limit else rows
    # A few T2Reranking rows have no positive passage: they cannot be scored, and counting them as
    # misses (or dividing by an empty ideal DCG) would distort every metric. Their passages still
    # join the pool as distractors.
    corpus, queries = pool(rows)
    dropped = [q for q, _, pos in queries if not pos]
    queries = [entry for entry in queries if entry[2]]
    if not queries:
        raise SystemExit("no scorable queries with a positive passage left; nothing to measure")
    syn_queries = QUERIES
    syn_docs = [p for _, p in PASSAGES] + DISTRACT
    syn_ids = [i for i, _ in PASSAGES] + [f"d{j:03d}" for j in range(len(DISTRACT))]
    lengths = [len(t) for t in corpus]
    log(
        event="start",
        utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        sample_sha256=sample_sha,
        queries=len(queries),
        dropped_no_positive=len(dropped),
        corpus=len(corpus),
        corpus_chars_median=statistics.median(lengths),
        corpus_chars_max=max(lengths),
        positives_median=statistics.median(len(p) for _, _, p in queries),
        candidates_median=statistics.median(len(c) for _, c, _ in queries),
        synonym_docs=len(syn_docs),
    )
    e5 = E5() if wanted is None or "multilingual-e5-small" in wanted else None
    results, cache = [], {}
    for model, mode in VARIANTS:
        if wanted and model not in wanted:
            continue
        enc_q, enc_p = encoder(model, mode, e5)
        if model not in cache:
            t0 = time.perf_counter()
            cache[model] = (enc_p(corpus), enc_p(syn_docs))
            log(
                event="passages",
                model=model,
                seconds=round(time.perf_counter() - t0, 1),
                n=len(corpus) + len(syn_docs),
            )
        cv, dv = cache[model]
        qv = enc_q([q for q, _, _ in queries])
        sq = enc_q([q for _, q, _ in syn_queries])
        lat = []
        for _, q, _ in syn_queries:
            t0 = time.perf_counter()
            enc_q([q])
            lat.append((time.perf_counter() - t0) * 1000)
        row = {
            "model": model,
            "mode": mode,
            "dims": int(cv.shape[1]),
            "query_ms_p50": round(statistics.median(lat), 1),
            **score_long_tail(qv, cv, queries),
            **score_synonyms(sq, dv, [g for _, _, g in syn_queries], syn_ids),
        }
        results.append(row)
        log(event="variant", **{k: v for k, v in row.items() if not isinstance(v, list)})
    path = EVIDENCE / f"embed-hard-{time.strftime('%H%M%S', time.gmtime())}.out"
    path.write_text(
        json.dumps(
            {
                "sample_sha256": sample_sha,
                "queries": len(queries),
                "dropped_no_positive": len(dropped),
                "corpus": len(corpus),
                "results": results,
            },
            ensure_ascii=False,
            indent=1,
        )
    )
    log(event="wrote", path=str(path))
    log(event="end", utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))


if __name__ == "__main__":
    main()
