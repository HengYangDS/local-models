"""Build the record projection the judge is given for each sample: items of that record's body with
their level and a 50-character words excerpt, never the one the message fed (the answer seat).

Default: every item in force (`state` active). With `--retrieve K`: the K items in force whose words
best match the message under BM25, so the judge sees a topic slice instead of the whole record.

Usage: local-models eval instruction-extraction project eval-levels.jsonl projections.jsonl
       [--retrieve K] [--check]
"""

import argparse
import collections
import json
import math
import re
import sys
import tomllib
from pathlib import Path

from local_models.capabilities.instruction_extraction.ledgers import read_jsonl
from local_models.core import screen

CONFIG = Path.home() / ".config/symphron/config.toml"
HEAD = re.compile(r"^### ([A-Z]+-\d+) · ([a-z]+) · ([a-z]+)\s*$", re.M)
WORDS = re.compile(r"^- [Ww]ords[:：]\s*(.*)$", re.M)
LEADING_DATE = re.compile(
    r"^(?:(?:\d{4}-\d{2}-\d{2}|\d{2}-\d{2})\s+\d{2}:\d{2}(?::\d{2})?|same message:)\s*[:：]?\s+"
)
TRUNCATE = 50


def bodies():
    config = tomllib.loads(CONFIG.read_text())
    return {r["name"]: Path(r["body"]) for r in config.get("record", [])}


def parse_body(path):
    text = path.read_text()
    marks = list(HEAD.finditer(text))
    items = []
    for index, mark in enumerate(marks):
        end = marks[index + 1].start() if index + 1 < len(marks) else len(text)
        words = WORDS.search(text, mark.end(), end)
        excerpt = LEADING_DATE.sub("", (words.group(1) if words else "").strip())
        items.append(
            {
                "id": mark.group(1),
                "level": mark.group(2),
                "state": mark.group(3),
                "words": excerpt[:TRUNCATE],
            }
        )
    return items


TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9_.\-]*|[一-鿿]")


def tokens(text):
    return [t.lower() for t in TOKEN.findall(text or "")]


def bm25_ranker(items_by_record):
    """A BM25 ranker over every item in force, so scores compare across one record's items."""
    corpus = [
        item for items in items_by_record.values() for item in items if item["state"] == "active"
    ]
    counts = {id(item): collections.Counter(tokens(item["words"])) for item in corpus}
    document_frequency = collections.Counter()
    for item in corpus:
        document_frequency.update(set(counts[id(item)]))
    total = len(corpus) or 1
    idf = {
        term: math.log(1 + (total - seen + 0.5) / (seen + 0.5))
        for term, seen in document_frequency.items()
    }
    lengths = [sum(counts[id(item)].values()) for item in corpus] or [1]
    average = sum(lengths) / len(lengths) or 1

    def score(message, item, k1=1.2, b=0.75):
        query = collections.Counter(tokens(message))
        document = counts[id(item)]
        length = sum(document.values()) or 1
        return sum(
            idf.get(term, 0.0)
            * (document[term] * (k1 + 1))
            / (document[term] + k1 * (1 - b + b * length / average))
            for term, weight in query.items()
            if weight and term in document
        )

    return score


def parser():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("src", help="the rows to project")
    p.add_argument("out", help="where the projections are written")
    p.add_argument("--retrieve", type=int, default=0, metavar="K", help="the K best items only")
    p.add_argument("--check", action="store_true", help="report the projections, write nothing")
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    src, out, top = args.src, args.out, args.retrieve
    rows = read_jsonl(src)
    cache = {}
    for row in rows:
        name = row["record"]
        if name not in cache:
            path = bodies().get(name)
            if path is None:
                raise SystemExit(f"no body declared for record {name!r}")
            cache[name] = parse_body(path)
    score = bm25_ranker(cache) if top else None
    projected, chars, kept = [], 0, []
    for row in rows:
        name = row["record"]
        excluded = row.get("label_item") or row.get("item")
        # Only items in force: done and replaced items no longer shape what a new message means, and
        # they doubled the prompt (ethos-product 31k -> 18k characters).
        items = [
            item for item in cache[name] if item["id"] != excluded and item["state"] == "active"
        ]
        if top:
            ranked = sorted(
                ((score(row["text"], item), item) for item in items), key=lambda pair: -pair[0]
            )
            items = [item for value, item in ranked[:top] if value > 0]
        record = {"sha256": row["sha256"], "record": name, "excluded": excluded, "items": items}
        projected.append(record)
        kept.append((row["text"], [item["id"] for item in items]))
        chars += len(json.dumps(items, ensure_ascii=False))

    if not projected:
        raise SystemExit("refused: no rows to project")
    if args.check:
        seen = {(p["record"], len(p["items"])) for p in projected}
        screen.info(
            f"check: {len(projected)} rows, {len(seen)} record/size pairs {sorted(seen)}, mean "
            f"{chars // len(projected)} chars of items per row"
        )
        for text, ids in kept[:3]:
            screen.info(f"  {text[:40]!r} -> {ids}")
        missing = [p["sha256"][:8] for p in projected if not p["items"]]
        if missing:
            raise SystemExit(f"rows without items: {missing[:5]}")
        return

    with open(out, "w") as stream:
        for record in projected:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    screen.info(f"wrote {len(projected)} projections to {out}")


if __name__ == "__main__":
    sys.exit(main())
