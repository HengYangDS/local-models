"""Render judged rows as the proposal list a person would read: one card per message the judge would
keep, one line per message it cannot judge, and a count for the ones it would not keep. Nothing is
written to any record.

Usage: local-models eval instruction-extraction proposals eval-levels.jsonl judged.jsonl
       proposals.md [--limit N] [--title TEXT]
"""

import argparse
import sys

from local_models.capabilities.instruction_extraction.ledgers import read_jsonl

LEVEL_NOTE = {
    "goal": "目标：要达成的结果",
    "constraint": "约束：一直生效的规则或边界",
    "decision": "决定：做过的选择，不再重开",
    "task": "任务：做一次的事",
    "question": "提问：留给 agent 以后回答",
    "correction": "更正：改动记录里已有的某一项",
    "unrelated": "不记：推进语、闲聊，或当轮就答完的问题",
    "ambiguous": "判不了",
}
CARD_KINDS = ("goal", "constraint", "decision", "task", "question", "correction")


def card(source, judged_row):
    target = (judged_row.get("target") or {}).get("entry")
    lines = [
        "> " + source["text"].strip().replace("\n", "\n> "),
        "",
        f"- 建议：**{judged_row['kind']}**（{LEVEL_NOTE[judged_row['kind']]}）；"
        f"置信度 {judged_row.get('confidence', 0)}",
    ]
    if judged_row.get("reading"):
        lines.append(f"- 读法草案：{judged_row['reading']}")
    if target:
        lines.append(f"- 指向记录里的 **{target}**（大概是这一项，落账前请确认）")
    if judged_row.get("evidence_span"):
        lines.append(f"- 证据：「{judged_row['evidence_span'][:80]}」")
    return "\n".join(lines)


def parser():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("labeled", help="the rows the judge read")
    p.add_argument("judged", help="the judge's output rows")
    p.add_argument("out", help="where the proposal list is written")
    p.add_argument("--limit", type=int, default=0, metavar="N", help="at most N cards")
    p.add_argument("--title", default="读法提案（全量）")
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    rows = {r["sha256"]: r for r in read_jsonl(args.labeled)}
    judged = read_jsonl(args.judged)
    out_path = args.out
    limit = args.limit

    # A message the ledger exported twice keeps one card: same text, same judgement.
    seen, distinct = set(), []
    for judged_row in judged:
        digest = judged_row["sample"]["sha256"]
        if digest in seen:
            continue
        seen.add(digest)
        distinct.append(judged_row)

    keep = [j for j in distinct if j["kind"] in CARD_KINDS]
    unsure = [j for j in distinct if j["kind"] == "ambiguous"]
    drop = [j for j in distinct if j["kind"] == "unrelated"]
    keep.sort(
        key=lambda j: (rows[j["sample"]["sha256"]]["record"], rows[j["sample"]["sha256"]]["time"])
    )
    if limit:
        keep = keep[:limit]

    parts, number, current = [], 0, None
    for judged_row in keep:
        source = rows[judged_row["sample"]["sha256"]]
        if source["record"] != current:
            current = source["record"]
            parts.append(f"## {current}")
        number += 1
        parts.append(
            f"### {number}. {source['time'][:16].replace('T', ' ')}\n\n" + card(source, judged_row)
        )

    header = [
        f"# {args.title}",
        "",
        f"判读结果：`{args.judged}`；消息取自 `{args.labeled}`。",
        f"{len(distinct)} 条不同消息：{len(keep)} 条给出提案，{len(unsure)} 条判不了，"
        f"{len(drop)} 条判为不记。",
        "每张卡对应一条消息，接受、改、拒都由人定；这份文件不写任何记录。",
        "级别与人对照的一致率约 0.56，读法是草案，不是结论；指向记录的那一项也只是大概。",
    ]
    if unsure:
        header += ["", "## 判不了的（不弹卡，只列原因）", ""]
        for judged_row in unsure[:60]:
            source = rows[judged_row["sample"]["sha256"]]
            reason = judged_row.get("abstain_reason") or "模型说不清"
            text = source["text"].strip().replace("\n", " ")[:60]
            header.append(f"- {source['time'][:10]} · {source['record']} · 「{text}」——{reason}")
        if len(unsure) > 60:
            header.append(f"- 其余 {len(unsure) - 60} 条同属弃权，未逐条列出。")

    with open(out_path, "w") as out:
        out.write("\n".join(header) + "\n\n" + "\n\n".join(parts) + "\n")
    print(
        f"wrote {len(keep)} cards, {len(unsure)} unsure, {len(drop)} not kept "
        f"({len(distinct)} distinct messages) to {out_path}"
    )


if __name__ == "__main__":
    sys.exit(main())
