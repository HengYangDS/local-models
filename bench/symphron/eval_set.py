"""Build the record-labeled evaluation sample at a requested size, with the previous agent turn.

A message is labeled by the record itself: a record item whose `Words` quote appears verbatim in
the message says what that message became. This tool matches quotes to ledger messages, keeps the
person's own messages only (relayed text and attach receipts are not theirs to judge), dedups on
sha256, and extends an existing labeled set to the requested number of distinct messages.

Context comes from the Claude Code transcript: for each message, the text blocks and
AskUserQuestion prompts of the last assistant turn before it, clipped to 4000 characters; the same
clip the sidecar applies. A message whose transcript or previous turn is missing keeps `context`
null and is counted, not dropped silently.

The size is not arbitrary. The contract in `docs/initiatives/symphron-判断层.md` asks for at least
225 distinct messages: five points of difference at 80% power under the normal approximation.

Surveyed 2026-12-14 (tool-survey "从记录正文构建带上下文的评测集"): no installed skill, library
entry or CLI builds this sample; the pieces exist here (body grammar, ledger export, transcripts),
so the tool stays.

Usage: eval_set.py --labeled FILE --size 225 --out FILE [--home DIR] [--transcripts DIR]
"""

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

HEAD = re.compile(r"^### ([A-Z]+-\d+) · ([a-z]+) · ([a-z]+)\s*$", re.M)
WORDS = re.compile(r"^- [Ww]ords[:：]\s*(.*)$", re.M)
QUOTE = re.compile(r"「([^」]*)」")
LIMIT = 4000


def ws(text):
    return re.sub(r"\s+", "", text or "")


def bodies(home):
    config = tomllib.loads((home / "config.toml").read_text())
    return {record["name"]: Path(record["body"]) for record in config.get("record", [])}


def parse_quotes(path):
    """One record item per entry: its id, level, and every 「」 quote from its Words line."""
    text = path.read_text()
    marks = list(HEAD.finditer(text))
    items = []
    for index, mark in enumerate(marks):
        end = marks[index + 1].start() if index + 1 < len(marks) else len(text)
        words = WORDS.search(text, mark.end(), end)
        quotes = [ws(q) for q in QUOTE.findall(words.group(1) if words else "") if len(ws(q)) >= 4]
        items.append({"id": mark.group(1), "level": mark.group(2), "quotes": quotes})
    return items


def ledger(home, record):
    path = home / "records" / record / "words.jsonl"
    return [json.loads(line)["entry"] for line in path.read_text().splitlines() if line.strip()]


def match(record, items, entries):
    """sha256 -> the item whose quote is the message's longest match, and the ledger entry."""
    pairs = [(quote, item) for item in items for quote in item["quotes"]]
    found = {}
    for entry in entries:
        text = ws(entry.get("text"))
        if not text:
            continue
        best = None
        for quote, item in pairs:
            if quote in text and (best is None or len(quote) > len(best[0])):
                best = (quote, item)
        if best:
            found[entry["sha256"]] = (best[1], entry)
    return found


def previous_agent_message(transcript, message_id):
    """The last assistant turn before this message: its text blocks and AskUserQuestion prompts."""
    last = None
    with transcript.open() as handle:
        for line in handle:
            if not line.strip():
                continue
            entry = json.loads(line)
            if entry.get("type") == "user" and entry.get("uuid") == message_id:
                return last
            if entry.get("type") != "assistant":
                continue
            parts = []
            for block in entry.get("message", {}).get("content", []):
                if block.get("type") == "text" and block.get("text", "").strip():
                    parts.append(block["text"].strip())
                elif block.get("type") == "tool_use" and block.get("name") == "AskUserQuestion":
                    for question in block.get("input", {}).get("questions", []):
                        if question.get("question"):
                            parts.append("[问] " + question["question"])
            if parts:
                last = "\n".join(parts)[:LIMIT]
    return last


def transcripts(root, session):
    return next(iter(sorted(root.glob(f"*/{session}.jsonl"))), None)


def load_labeled(path):
    rows, seen = [], set()
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row["sha256"] in seen:
            continue
        seen.add(row["sha256"])
        rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--labeled", required=True, help="existing labeled rows to keep")
    parser.add_argument("--size", type=int, default=225, help="distinct messages wanted")
    parser.add_argument("--out", required=True)
    parser.add_argument("--home", default=str(Path("~/.config/symphron").expanduser()))
    parser.add_argument("--transcripts", default=str(Path("~/.claude/projects").expanduser()))
    args = parser.parse_args()

    home = Path(args.home)
    root = Path(args.transcripts)
    rows = load_labeled(Path(args.labeled))
    have = {row["sha256"] for row in rows}

    candidates = []
    for record, body in bodies(home).items():
        items = parse_quotes(body)
        found = match(record, items, ledger(home, record))
        for sha, (item, entry) in found.items():
            if sha in have:
                continue
            if entry.get("source") != "own":
                continue
            if (entry.get("text") or "").lstrip().startswith("<!-- attach -->"):
                continue
            candidates.append((record, sha, item, entry))
    candidates.sort(key=lambda c: (c[0], c[1]))

    added, missing_context = 0, 0
    for record, sha, item, entry in candidates:
        if len(rows) >= args.size:
            break
        transcript = transcripts(root, entry.get("session"))
        context = previous_agent_message(transcript, entry.get("message_id")) if transcript else None
        if context is None:
            missing_context += 1
        rows.append(
            {
                "record": record,
                "agent": entry.get("agent"),
                "session": entry.get("session"),
                "message_id": entry.get("message_id"),
                "time": entry.get("timestamp"),
                "sha256": sha,
                "source": entry.get("source"),
                "origin_class": "own",
                "text": entry["text"],
                "item": item["id"],
                "label_kind": "new_instruction",
                "label_rule": f"record-item:{item['id']}",
                "label_level": item["level"],
                "set": "ext",
                "context": {"previous_agent_message": context} if context else None,
            }
        )
        added += 1

    Path(args.out).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
    from collections import Counter

    print(
        f"wrote {len(rows)} rows ({added} new, {missing_context} without context) to {args.out}\n"
        f"levels {dict(Counter(row['label_level'] for row in rows))}\n"
        f"sets {dict(Counter(row.get('set') for row in rows))}"
    )


if __name__ == "__main__":
    main()
