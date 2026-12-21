"""Render a replay's proposals for review: a Markdown sheet to read, and a one-card-at-a-time HTML
page to mark up.

Reads the scratch home the replay wrote (proposals.jsonl beside words.jsonl). Both outputs come
from one list of cards, so they cannot disagree. The HTML page shows one card at a time with the
proposed level and reading already filled in: the person fixes what is wrong and accepts, or
rejects; whether the level or the reading was changed is read from the difference, and the time
on each card is measured while the page is visible. Marks are kept in the page's localStorage and
can be exported as JSON. Nothing is written to any record.

Surveyed 2026-12-15 (tool-survey "交互式审阅卡片 逐张打标 自动计时 导出结果 HTML"): no deployed
skill, library entry or CLI marks up cards with per-card timing; answer-me-with-html builds static
explainer pages only, so the page is generated here.

Usage: local-models eval instruction-extraction cards --home DIR --out FILE [--html FILE]
"""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

from local_models.capabilities.instruction_extraction.ledgers import read_jsonl
from local_models.core import screen

LEVELS = ("goal", "constraint", "decision", "task", "question")
LEVEL_NOTE = {
    "goal": "目标",
    "constraint": "约束",
    "decision": "决定",
    "task": "任务",
    "question": "提问",
    "correction": "更正",
    "unrelated": "不记",
    "ambiguous": "判不了",
}


def local_time(stamp):
    """A ledger timestamp (UTC, ISO 8601) in this host's local time, to the minute."""
    try:
        return (
            datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            .astimezone()
            .strftime("%m-%d %H:%M")
        )
    except AttributeError, ValueError:
        return stamp or ""


def entries(path):
    if not path.exists():
        return []
    return [row["entry"] for row in read_jsonl(path)]


def collect(home):
    """Every stored proposal, split into cards, abstentions and the unrelated count."""
    cards, abstentions, unrelated = [], [], 0
    for folder in sorted((home / "records").iterdir()):
        words = {e["sha256"]: e for e in entries(folder / "words.jsonl")}
        for entry in entries(folder / "proposals.jsonl"):
            text = (words.get(entry.get("sha256"), {}).get("text") or "").strip()
            answer = entry.get("answer") or {}
            kind = answer.get("kind")
            if kind == "unrelated":
                unrelated += 1
            elif kind == "ambiguous" or answer.get("abstain_reason"):
                abstentions.append(
                    {
                        "record": folder.name,
                        "text": text,
                        "reason": answer.get("abstain_reason") or "",
                    }
                )
            else:
                cards.append(
                    {
                        "number": len(cards) + 1,
                        "record": folder.name,
                        "time": local_time(entry.get("time")),
                        "message_id": entry.get("message_id"),
                        "sha256": entry.get("sha256"),
                        # one mark per message: the same words sent twice are two cards
                        "key": f"{entry.get('message_id')}|{entry.get('question') or ''}",
                        "text": text,
                        "kind": kind,
                        "confidence": answer.get("confidence", 0),
                        "reading": answer.get("reading") or "",
                        "evidence": (answer.get("evidence_span") or "")[:80],
                        "target": (answer.get("target") or {}).get("entry"),
                    }
                )
    return cards, abstentions, unrelated


def markdown(cards, abstentions, unrelated):
    lines = [
        "# 真实提案审阅（回放）",
        "",
        f"卡片 {len(cards)} 张，判不了 {len(abstentions)} 条，不记（unrelated）{unrelated} 条。",
        "",
    ]
    for card in cards:
        quote = "\n".join("> " + line for line in card["text"].splitlines() or [""])
        lines += [f"### {card['number']}. {card['record']} · {card['time']}", "", quote, ""]
        lines.append(
            f"- 建议：**{card['kind']}**（{LEVEL_NOTE.get(card['kind'], card['kind'])}）；"
            f"置信度 {card['confidence']}"
        )
        if card["reading"]:
            lines.append(f"- 读法：{card['reading']}")
        if card["target"]:
            lines.append(f"- 指向：{card['target']}")
        if card["evidence"]:
            lines.append(f"- 证据：「{card['evidence']}」")
        lines.append("")
    if abstentions:
        lines += ["## 判不了", ""]
        lines += [f"- {a['record']}（{a['reason']}）：「{a['text'][:60]}」" for a in abstentions]
        lines.append("")
    return "\n".join(lines)


# The review page: one card at a time, marks kept in the browser, a summary at the end.
PAGE = Path(__file__).with_name("review-page.html").read_text(encoding="utf-8")


def page(cards, key):
    values = {
        "__CARDS__": cards,
        "__LEVELS__": list(LEVELS),
        "__NOTE__": LEVEL_NOTE,
        "__KEY__": key,
    }

    def data(match):
        return json.dumps(values[match.group(0)], ensure_ascii=False).replace("</", "<\\/")

    # One pass, so a message that contains a placeholder is not replaced a second time.
    return re.sub("|".join(values), data, PAGE)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--home", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--html", type=Path)
    options = parser.parse_args(argv)

    cards, abstentions, unrelated = collect(options.home)
    options.out.parent.mkdir(parents=True, exist_ok=True)
    options.out.write_text(markdown(cards, abstentions, unrelated), encoding="utf-8")
    if options.html:
        options.html.parent.mkdir(parents=True, exist_ok=True)
        options.html.write_text(page(cards, options.home.parent.name), encoding="utf-8")
    screen.info(
        f"cards {len(cards)}, abstained {len(abstentions)}, unrelated {unrelated} -> {options.out}"
        + (f", {options.html}" if options.html else "")
    )


if __name__ == "__main__":
    sys.exit(main())
