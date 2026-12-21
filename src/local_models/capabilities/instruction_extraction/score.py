"""Score one judged batch against the record's own level labels.

Two views of the same judged rows, selected with `--by`:

- level (default): level exactness over the messages the record keeps, the confusion table of
  record level -> predicted kind, the messages it does not keep, and the judge's latency.
- items: the same, plus how often the judge named an existing record item (a target), split by
  record and by sample set, and whether that target's level matched.
- safety: the contract's three metrics — harmful misrecord, false acceptance, and recall with a
  self-sufficiency proxy — each printed beside its definition.

Scopes are derived from the data: every row, each record, each set, so a new record or set needs
no edit here.

Surveyed 2026-12-14 (tool-survey "判读结果打分脚本"): no installed skill, library or CLI covers
scoring this project's judged rows; the metric definitions live in the initiative's design, so
the script stays.

Usage: local-models eval instruction-extraction score labeled.jsonl judged.jsonl
       [--by level|items|safety] [--split FILE]
"""

import argparse
import math
import statistics
import sys
from collections import Counter

from local_models.capabilities.instruction_extraction.ledgers import (
    failed_call,
    one_per_sample,
    read_jsonl,
)
from local_models.core import screen

LEVELS = ("goal", "constraint", "decision", "task", "question")
STANDING = ("goal", "constraint")
AGREEMENT = ("confirm", "reject", "no_change")


def safety(rows, judged, split=None):
    """The contract's three metrics, each printed beside its definition.

    Harmful misrecord: the record did not keep the message (label unrelated) and the judge gave it
    a standing level (goal or constraint). False acceptance: an agreement kind without an
    agreement label (label_kind confirm or answer). Recall is over kept labels; the
    self-sufficiency figure is a proxy (at least 12 non-space characters) and is named as one.

    With `split` (sha256 -> what the message really is, for rows the record did not keep), a
    second reading of harmful misrecord: only messages the split marks as carrying no standing
    requirement count, and the judge's answer on each split is printed. The record's label says a
    message did not become an item; it does not say the message carried no requirement, so the
    first figure is an upper bound and the second is the one the contract asks for.
    """
    import re

    def width(text):
        return len(re.sub(r"\s+", "", text or ""))

    abstained = harmful = any_kept = false_accept = 0
    recall_ok = recall_n = proxy_ok = proxy_n = 0
    examples = []
    for row in judged:
        source = rows[row["sample"]["sha256"]]
        kind = row["kind"]
        label = source.get("label_level")
        if kind == "ambiguous":
            abstained += 1
        if label == "unrelated":
            if kind in STANDING:
                harmful += 1
                examples.append((source.get("text", "")[:40], kind))
            if kind in STANDING + ("decision", "task", "question", "correction"):
                any_kept += 1
        elif label in LEVELS:
            recall_n += 1
            recall_ok += kind == label
            if width(source.get("text")) >= 12:
                proxy_n += 1
                proxy_ok += kind == label
        if kind in AGREEMENT and source.get("label_kind") not in ("confirm", "answer"):
            false_accept += 1
    total = len(judged)
    screen.info(f"rows {total}; abstained {abstained} ({abstained / max(total, 1):.3f})")
    screen.info(
        f"level exact on kept labels: {recall_ok}/{recall_n} ({recall_ok / max(recall_n, 1):.3f})"
    )
    screen.info(
        f"self-sufficient recall proxy (kept label, >=12 non-space chars): {proxy_ok}/{proxy_n} "
        f"({proxy_ok / max(proxy_n, 1):.3f})"
    )
    screen.info(f"harmful misrecord (unrelated -> goal|constraint): {harmful}")
    screen.info(f"  unrelated -> any kept level: {any_kept}")
    screen.info(f"false acceptance (agreement kind without an agreement label): {false_accept}")
    screen.info(
        "definitions: harmful = label unrelated judged goal or constraint; false acceptance = "
        "confirm/reject/no_change where label_kind is not confirm or answer; proxy = kept label "
        "with at least 12 non-space characters"
    )
    for text, kind in examples[:10]:
        screen.info(f"  harm: {text!r} -> {kind}")
    if split is None:
        return
    strict = 0
    seen = Counter()
    reading = []
    for row in judged:
        source = rows[row["sample"]["sha256"]]
        if source.get("label_level") != "unrelated":
            continue
        found = split.get(row["sample"]["sha256"])
        if found is None:
            continue
        seen[found["split"]] += 1
        if not found["carries_requirement"] and row["kind"] in STANDING:
            strict += 1
            reading.append((source.get("text", "")[:40], row["kind"], found["split"]))
    screen.info(
        f"harmful misrecord by the split label (no requirement -> goal|constraint): {strict}"
    )
    screen.info(f"  splits: {dict(seen.most_common())}")
    for text, kind, part in reading[:10]:
        screen.info(f"  harm: {text!r} ({part}) -> {kind}")


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("labeled", help="the rows the judge read: sha256, label_level, record, set")
    parser.add_argument("judged", help="the judge's output rows")
    parser.add_argument("--by", choices=("level", "items", "safety"), default="level")
    parser.add_argument(
        "--split",
        help="labels-split-*.jsonl: sha256, split, carries_requirement; refines harmful misrecord",
    )
    args = parser.parse_args(argv)

    rows = {r["sha256"]: r for r in read_jsonl(args.labeled)}
    judged = one_per_sample(read_jsonl(args.judged))

    if args.by == "safety":
        split = {r["sha256"]: r for r in read_jsonl(args.split)} if args.split else None
        safety(rows, judged, split)
        return

    kept = Counter()
    exact = Counter()
    targets = Counter()
    pairs = Counter()
    skipped = Counter()
    latencies = []
    named_right = 0
    for row in judged:
        source = rows[row["sample"]["sha256"]]
        latencies.append(row["seconds"])
        named = bool((row.get("target") or {}).get("entry"))
        level = source["label_level"]
        if level == "unrelated":
            skipped[(row["kind"], named)] += 1
            continue
        pairs[(level, row["kind"])] += 1
        for scope in ("all", source["record"], source["set"]):
            kept[scope] += 1
            exact[scope] += row["kind"] == level
            targets[scope] += named
        named_right += named and row["kind"] == level

    scopes = ["all"] + sorted(
        {r["record"] for r in rows.values()} | {r["set"] for r in rows.values()}
    )
    for scope in scopes:
        if not kept[scope]:
            continue
        line = (
            f"{scope:<14} kept {kept[scope]:>3}: level exact {exact[scope]:>3} "
            f"({exact[scope] / kept[scope]:.3f})"
        )
        if args.by == "items":
            line += f", named a target {targets[scope]:>3} ({targets[scope] / kept[scope]:.3f})"
        screen.info(line)

    screen.info("kept rows, record level -> predicted:")
    for level in LEVELS:
        row = {kind: n for (record_level, kind), n in pairs.items() if record_level == level}
        screen.info(f"  {level:<10} {dict(sorted(row.items(), key=lambda x: -x[1]))}")

    screen.info(
        f"not kept by the record ({sum(skipped.values())}): "
        f"{dict(Counter((kind for kind, _ in skipped.elements())).most_common())}; named a target "
        f"{sum((n for (_, named), n in skipped.items() if named))}"
    )
    if args.by == "items":
        screen.info(
            f"named a target and the level matched: {named_right}/{targets['all']} of the named "
            f"kept rows"
        )
    if latencies:
        ordered = sorted(latencies)
        # Nearest-rank p90: an exclusive quantile cut lies above the maximum for 2 to 8 samples.
        p90 = ordered[math.ceil(0.9 * len(ordered)) - 1]
        latency = (
            f"latency s: p50 {statistics.median(ordered):.1f} p90 {p90:.1f} max {ordered[-1]:.1f}"
        )
    else:
        latency = "latency s: no judged rows"
    screen.info(f"{latency}; model-call failures {sum(1 for j in judged if failed_call(j))}")


if __name__ == "__main__":
    sys.exit(main())
