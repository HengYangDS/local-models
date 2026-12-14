"""Score one judged batch against the record's own level labels.

Two views of the same judged rows, selected with `--by`:

- level (default): level exactness over the messages the record keeps, the confusion table of
  record level -> predicted kind, the messages it does not keep, and the judge's latency.
- items: the same, plus how often the judge named an existing record item (a target), split by
  record and by sample set, and whether that target's level matched.

Scopes are derived from the data: every row, each record, each set, so a new record or set needs
no edit here.

Surveyed 2026-12-14 (tool-survey "判读结果打分脚本"): no installed skill, library or CLI covers
scoring this project's judged rows; the metric definitions live in the initiative's design, so
the script stays.

Usage: score.py labeled.jsonl judged.jsonl [--by level|items]
"""

import argparse
import json
import statistics
from collections import Counter

LEVELS = ("goal", "constraint", "decision", "task", "question")


def load(path):
    with open(path) as handle:
        return [json.loads(line) for line in handle if line.strip()]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("labeled", help="the rows the judge read: sha256, label_level, record, set")
    parser.add_argument("judged", help="the judge's output rows")
    parser.add_argument("--by", choices=("level", "items"), default="level")
    args = parser.parse_args()

    rows = {r["sha256"]: r for r in load(args.labeled)}
    judged = load(args.judged)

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

    scopes = ["all"] + sorted({r["record"] for r in rows.values()} | {r["set"] for r in rows.values()})
    for scope in scopes:
        if not kept[scope]:
            continue
        line = (f"{scope:<14} kept {kept[scope]:>3}: level exact {exact[scope]:>3} "
                f"({exact[scope] / kept[scope]:.3f})")
        if args.by == "items":
            line += (f", named a target {targets[scope]:>3} ({targets[scope] / kept[scope]:.3f})")
        print(line)

    print("kept rows, record level -> predicted:")
    for level in LEVELS:
        row = {kind: n for (record_level, kind), n in pairs.items() if record_level == level}
        print(f"  {level:<10} {dict(sorted(row.items(), key=lambda x: -x[1]))}")

    print(f"not kept by the record ({sum(skipped.values())}): "
          f"{dict(Counter(kind for kind, _ in skipped.elements()).most_common())}; "
          f"named a target {sum(n for (_, named), n in skipped.items() if named)}")
    if args.by == "items":
        print(f"named a target and the level matched: {named_right}/{targets['all']} of the named kept rows")
    print(f"latency s: p50 {statistics.median(latencies):.1f} "
          f"p90 {statistics.quantiles(latencies, n=10)[8]:.1f} max {max(latencies):.1f}; "
          f"model-call failures "
          f"{sum(1 for j in judged if (j.get('abstain_reason') or '').startswith('model call failed'))}")


if __name__ == "__main__":
    main()
