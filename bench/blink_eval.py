"""Measure the static code embedding that semble already uses: minishlab/blink-code-16M-int8.

semble 0.7.4 ranks with a hybrid of this model's cosine scores and BM25; alpha weights the two
(1.0 = semantic only, 0.0 = BM25 only, None = its own query-type guess). The question here is
whether the semantic half earns its place on this repository, which is a Python codebase with
English docstrings and Chinese documents.

Gold: every code chunk whose top-level docstring is natural language. The first paragraph of the
docstring is the query and the chunk's own location is the target; all other chunks are
distractors. A query that repeats its own identifier is dropped, since BM25 would then match the
name and the measurement would say nothing about behaviour search.

Symbol set: the definition's own name, which is how an agent searches when it knows the symbol; it
shows what the code-tuned reranker is tuned for.

Chinese probe: ten hand-written queries, each naming one function of this repository in Chinese,
to show what the model does when the query language differs from the corpus. Small by design.

No ticket: CPU only, one model of 16M parameters.

Surveyed 2026-12-12: tool-survey found no skill or CLI that measures a code embedding against a
repository's own docstrings; semble's index and search are used as they ship.
"""

import argparse
import ast
import json
import statistics
import textwrap
import time

from semble.index import SembleIndex
from semble.types import ContentType

from paths import EVIDENCE, REPO

# (file, definition text, Chinese query). The text is matched inside a chunk, not by line.
PROBE = [
    ("embed_hard.py", "def literal(", "从另一个脚本里读出顶层常量，不执行它"),
    ("embed_hard.py", "def pool(", "把每道题的候选合成一个去重语料，并记下每题的正例"),
    ("embed_hard.py", "def average_precision(", "逐题算平均精度"),
    ("embed_hard.py", "def score_synonyms(", "算近义干扰题里正确段落的命中名次"),
    ("embed_hard.py", "class E5:", "在 CPU 上跑 e5 小模型，输出归一化向量"),
    ("paths.py", "def evidence(", "返回某项评测的证据目录"),
    ("ocr_degraded.py", "def coverage(", "算识别结果覆盖了多少真值字"),
    ("ocr_degraded.py", "def perspective(", "给页面做透视变形"),
    ("ocr_degraded.py", "def shadow(", "给页面加阴影"),
    ("ocr_degraded.py", "def lowres(", "把页面缩小再放大，模拟低分辨率"),
]
SETTINGS = [("hybrid (auto)", None, True), ("BM25 only", 0.0, True), ("semantic only", 1.0, True), ("hybrid, no rerank", None, False)]


def gold(chunks):
    """(query, file, start_line) from every docstring in the repository's Python files.

    Parsing whole files rather than chunks: a chunk usually starts inside a body, so an AST of the
    chunk finds only the few definitions that happen to begin a chunk. Each docstring is mapped to
    the chunk that contains its definition's line.
    """
    by_file = {}
    for chunk in chunks:
        by_file.setdefault(chunk.file_path, []).append(chunk)
    items, symbols, seen = [], [], set()
    for path in sorted(REPO.rglob("*.py")):
        rel = str(path.relative_to(REPO))
        if "build" in path.parts or rel not in by_file:
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        names = {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
                continue
            doc = ast.get_docstring(node, clean=True)
            if not doc:
                continue
            para = " ".join(doc.strip().split("\n\n")[0].split())
            if len(para) < 25 or para in seen:
                continue
            if any(name.lower() in para.lower().split() for name in names):
                continue
            line = 1 if isinstance(node, ast.Module) else node.lineno
            chunk = next((c for c in by_file[rel] if c.start_line <= line <= c.end_line), None)
            if chunk is None:
                continue
            seen.add(para)
            items.append((para, rel, chunk.start_line))
            if not isinstance(node, ast.Module):
                symbols.append((node.name, rel, chunk.start_line))
    return items, symbols


def probe_targets(chunks):
    """Resolve each Chinese probe to the location of its function's chunk."""
    items = []
    for file, needle, query in PROBE:
        hits = [c for c in chunks if c.file_path.endswith(file) and needle in c.content]
        if len(hits) == 1:
            items.append((query, hits[0].file_path, hits[0].start_line))
    return items


def rank(results, file, line):
    for i, result in enumerate(results, 1):
        if result.chunk.file_path == file and result.chunk.start_line == line:
            return i
    return None


def score(index, items, alpha, rerank, top_k=10):
    ranks, latency = [], []
    for query, file, line in items:
        start = time.perf_counter()
        results = index.search(query, top_k=top_k, alpha=alpha, rerank=rerank)
        latency.append((time.perf_counter() - start) * 1000)
        ranks.append(rank(results, file, line))
    n = len(ranks)
    return {
        "n": n,
        "hit1": round(sum(r == 1 for r in ranks) / n, 3),
        "hit5": round(sum(r is not None and r <= 5 for r in ranks) / n, 3),
        "mrr10": round(sum(1 / r for r in ranks if r) / n, 3),
        "query_ms_p50": round(statistics.median(latency), 1),
        "ranks": ranks,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, help="Use only the first N gold queries (smoke test).")
    args = parser.parse_args()

    t0 = time.perf_counter()
    index = SembleIndex.from_path(REPO, content=ContentType.CODE)
    build = round(time.perf_counter() - t0, 1)
    items, symbols = gold(index.chunks)
    items = items[: args.limit]
    symbols = symbols[: args.limit] if args.limit else symbols
    probes = probe_targets(index.chunks)
    log = lambda **event: print(json.dumps(event, ensure_ascii=False), flush=True)

    log(event="start", utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), chunks=len(index.chunks),
        build_seconds=build, gold=len(items), symbols=len(symbols), probe=len(probes))
    rows = []
    for name, alpha, rerank in SETTINGS:
        row = {
            "setting": name,
            "english": score(index, items, alpha, rerank),
            "symbols": score(index, symbols, alpha, rerank),
            "chinese": score(index, probes, alpha, rerank),
        }
        rows.append(row)
        log(event="setting", setting=name,
            en_hit1=row["english"]["hit1"], en_hit5=row["english"]["hit5"], en_mrr=row["english"]["mrr10"],
            sym_hit1=row["symbols"]["hit1"], sym_hit5=row["symbols"]["hit5"], sym_mrr=row["symbols"]["mrr10"],
            zh_hit1=row["chinese"]["hit1"], zh_hit5=row["chinese"]["hit5"], zh_mrr=row["chinese"]["mrr10"])
    path = EVIDENCE / f"blink-{time.strftime('%H%M%S', time.gmtime())}.out"
    path.write_text(json.dumps({"chunks": len(index.chunks), "build_seconds": build, "gold": len(items),
                                "symbols": len(symbols), "probe": len(probes), "results": rows},
                               ensure_ascii=False, indent=1))
    log(event="wrote", path=str(path))
    log(event="end", utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))


if __name__ == "__main__":
    main()
