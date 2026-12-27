"""Measure a static code embedding through semble: minishlab/blink-code-16M-int8 by default,
or --model.

semble 0.7.4 ranks with a hybrid of this model's cosine scores and BM25; alpha weights the two
(1.0 = semantic only, 0.0 = BM25 only, None = its own query-type guess). The question here is
whether the semantic half earns its place on a codebase: this repository by default, and any
other checkout passed with --root.

Gold comes from the code itself: every Python docstring and every TypeScript JSDoc comment is a
natural-language description of one definition, and the definition's own chunk is its target. A
query that repeats its own identifier is dropped, since BM25 would then match the name and the
measurement would say nothing about behaviour search. A whole file is parsed, not a chunk: most
chunks begin inside a body, so an AST of a chunk finds only the few definitions that start one
(12 of 486 here on 2026-12-12).

Symbol set: the definition's own name, which is how an agent searches when it knows the symbol; it
shows what the code-tuned reranker is tuned for.

Chinese probe: ten hand-written queries naming functions of this repository, to show what the
model does when the query language differs from the corpus. Small by design, and it resolves only
against this repository.

No ticket: CPU only, one model of 16M parameters.

Surveyed 2026-12-12: tool-survey found no skill or CLI that measures a code embedding against a
repository's own docstrings; semble's index and search are used as they ship.

--model names another semble model (the catalog's potion-code-16m, for example) and is passed to
SembleIndex.from_path(model_path=...); the evidence file records the model name it was given
(the resolved default when omitted).
"""

import argparse
import ast
import collections
import hashlib
import json
import os
import re
import statistics
import sys
import time
from pathlib import Path

from semble.index import SembleIndex
from semble.types import ContentType

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
from local_models.core import screen
from local_models.core.paths import EVIDENCE, REPO

SKIP = {"node_modules", "build", "dist", ".venv", "venv", "__pycache__", ".git", "tmp"}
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
SETTINGS = [
    ("hybrid (auto)", None, True),
    ("BM25 only", 0.0, True),
    ("semantic only", 1.0, True),
    ("hybrid, no rerank", None, False),
]
DECL = re.compile(
    r"^(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|class|interface|type)\s+(\w+)|^(?:export\s+)?(?:const|let)\s+(\w+)\s*="
)


def log(event: str, **fields) -> None:
    screen.event(event, **fields)


def py_defs(path):
    """(name, line, docstring, all names in the file) for every documented definition."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError:
        return []
    names = {
        n.name
        for n in ast.walk(tree)
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    }
    out = []
    # A module docstring describes its file's purpose; line 1 lands in the file's first chunk.
    module_doc = ast.get_docstring(tree, clean=True)
    if module_doc:
        out.append((None, 1, module_doc, names))
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            doc = ast.get_docstring(node, clean=True)
            if doc:
                out.append((node.name, node.lineno, doc, names))
    return out


def ts_defs(path):
    """(name, line, jsdoc, all names in the file) for each declaration with a /** */ block above."""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    names = {(m.group(1) or m.group(2)) for m in map(DECL.match, lines) if m}
    out, i = [], 0
    while i < len(lines):
        start = lines[i].find("/*")
        if start >= 0 and lines[i].startswith("/**", start):
            buf, j = lines[i][start + 3 :], i
            while "*/" not in buf and j + 1 < len(lines):
                j += 1
                buf += "\n" + lines[j]
            body = buf.split("*/", 1)[0]
            block = [part.strip().lstrip("/*").strip() for part in body.splitlines()]
            for k in range(j + 1, min(j + 4, len(lines))):
                match = DECL.match(lines[k])
                if match:
                    text = " ".join(part for part in block if part and not part.startswith("@"))
                    out.append((match.group(1) or match.group(2), k + 1, text, names))
                    break
            i = j + 1
            continue
        i += 1
    return out


def gold(root, chunks, cap):
    """(items, symbols): queries from doc comments, and symbol names, each mapped to its chunk."""
    by_file = {}
    for chunk in chunks:
        by_file.setdefault(chunk.file_path, []).append(chunk)
    items, symbols, seen = [], [], set()
    paths = [
        p
        for p in sorted(root.rglob("*"))
        if p.is_file() and p.suffix in (".py", ".ts") and not SKIP & set(p.relative_to(root).parts)
    ]
    for path in paths:
        rel = path.relative_to(root).as_posix()
        if rel not in by_file:
            continue
        for name, line, doc, names in py_defs(path) if path.suffix == ".py" else ts_defs(path):
            para = " ".join(doc.strip().split("\n\n")[0].split())
            if len(para) < 25 or para in seen:
                continue
            # Whole word-character tokens: `foo()`, `foo.` and `(foo)` all name `foo`.
            if set(re.findall(r"\w+", para.lower())) & {n.lower() for n in names}:
                continue
            chunk = next((c for c in by_file[rel] if c.start_line <= line <= c.end_line), None)
            if chunk is None:
                continue
            seen.add(para)
            items.append((para, rel, chunk.start_line))
            if name:
                symbols.append((name, rel, chunk.start_line))

    # A name defined in several places has no single gold chunk; counting it as a miss for
    # each copy would score the retriever wrong for a legitimate answer.
    name_counts = collections.Counter(name for name, _, _ in symbols)
    symbols = [row for row in symbols if name_counts[row[0]] == 1]

    # A deterministic cap keeps a large checkout comparable in cost to this repository's run.
    def by_hash(rows):
        return sorted(rows, key=lambda row: hashlib.md5(row[0].encode()).hexdigest())[:cap]

    return by_hash(items), by_hash(symbols)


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
    if not ranks:
        return {
            "n": 0,
            "hit1": None,
            "hit5": None,
            "mrr10": None,
            "query_ms_p50": None,
            "ranks": [],
        }
    return {
        "n": len(ranks),
        "hit1": round(sum(r == 1 for r in ranks) / len(ranks), 3),
        "hit5": round(sum(r is not None and r <= 5 for r in ranks) / len(ranks), 3),
        "mrr10": round(sum(1 / r for r in ranks if r) / len(ranks), 3),
        "query_ms_p50": round(statistics.median(latency), 1),
        "ranks": ranks,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--root", default=str(REPO), help="Checkout to index (default: this repository)."
    )
    parser.add_argument(
        "--limit", type=int, help="Use only the first N queries per set (smoke test)."
    )
    parser.add_argument(
        "--max-gold", type=int, default=120, help="Cap per query set, chosen by query hash."
    )
    parser.add_argument("--tag", help="Name for the evidence file (default: blink-<root name>).")
    parser.add_argument(
        "--model",
        help="Model name or path for semble (default: semble's own,"
        " minishlab/blink-code-16M-int8).",
    )
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be at least 1")
    if args.max_gold < 1:
        parser.error("--max-gold must be at least 1")
    root = Path(args.root).resolve()

    if args.model:
        model = args.model
    else:
        from semble.utils import resolve_model_name

        model = resolve_model_name()

    t0 = time.perf_counter()
    index = SembleIndex.from_path(root, content=ContentType.CODE, model_path=model)
    build = round(time.perf_counter() - t0, 1)
    items, symbols = gold(root, index.chunks, args.max_gold)
    if args.limit:
        items, symbols = items[: args.limit], symbols[: args.limit]
    if not items:
        raise SystemExit(f"no documented definitions under {root}; nothing to score")
    probes = probe_targets(index.chunks) if root == REPO.resolve() else []

    log(
        event="start",
        root=str(root),
        model=model,
        chunks=len(index.chunks),
        build_seconds=build,
        gold=len(items),
        symbols=len(symbols),
        probe=len(probes),
    )
    rows = []
    for name, alpha, rerank in SETTINGS:
        row = {
            "setting": name,
            "english": score(index, items, alpha, rerank),
            "symbols": score(index, symbols, alpha, rerank),
            "chinese": score(index, probes, alpha, rerank),
        }
        rows.append(row)
        log(
            event="setting",
            setting=name,
            en_hit1=row["english"]["hit1"],
            en_hit5=row["english"]["hit5"],
            en_mrr=row["english"]["mrr10"],
            sym_hit1=row["symbols"]["hit1"],
            sym_hit5=row["symbols"]["hit5"],
            sym_mrr=row["symbols"]["mrr10"],
            zh_hit1=row["chinese"]["hit1"],
            zh_hit5=row["chinese"]["hit5"],
            zh_mrr=row["chinese"]["mrr10"],
        )
    tag = args.tag or f"blink-{root.name}"
    path = EVIDENCE / f"{tag}-{time.strftime('%H%M%S', time.gmtime())}.out"
    path.write_text(
        json.dumps(
            {
                "root": str(root),
                "model": model,
                "chunks": len(index.chunks),
                "build_seconds": build,
                "gold": len(items),
                "symbols": len(symbols),
                "probe": len(probes),
                "results": rows,
            },
            ensure_ascii=False,
            indent=1,
        )
    )
    log(event="wrote", path=str(path))
    log(event="end")


if __name__ == "__main__":
    main()
