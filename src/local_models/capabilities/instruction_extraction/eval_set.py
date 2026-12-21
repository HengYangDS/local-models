"""Build the record-labeled evaluation sample at a requested size, with the previous agent turn.

A message is labeled by the record itself: a record item whose `Words` quote appears verbatim in
the message says what that message became. This tool matches quotes to ledger messages, keeps the
person's own messages only, dedups on sha256, and extends an existing labeled set to the requested
number of distinct messages. Relayed text is not the person's to judge. A message that quotes an
earlier one is matched on what the person wrote below the quote, never on the quote itself: the
same words recur there, and 10 of the 59 quoting messages would carry a label they did not earn.

Context comes from the Claude Code transcript: for each message, the text blocks and
AskUserQuestion prompts of the last assistant turn before it, clipped to 4000 characters; the same
clip the sidecar applies. A message whose transcript or previous turn is missing keeps `context`
null and is counted, not dropped silently.

The size is not arbitrary. The evaluation protocol in
`docs/research/instruction-extraction/2026-12-14-proposal-contract-and-replays.md` asks for at least
225 distinct messages: five points of difference at 80% power under the normal approximation.

Surveyed 2026-12-14 (tool-survey "从记录正文构建带上下文的评测集"): no installed skill, library
entry or CLI builds this sample; the pieces exist here (body grammar, ledger export, transcripts),
so the tool stays.

Usage: local-models eval instruction-extraction eval-set --labeled FILE --size 225 --out FILE
       [--home DIR] [--transcripts DIR]
       [--shapes plain|quote|plain,quote]
"""

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

from local_models.capabilities.instruction_extraction.judge import split_quote
from local_models.core import screen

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
        text = ws(split_quote(entry.get("text"))[0])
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
    """The last assistant turn before this message: its text blocks and AskUserQuestion prompts.

    None when the transcript never holds this message id: another turn's context would mislabel it.
    """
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
    return None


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


def shape_of(text):
    return "quote" if (text or "").lstrip().startswith("<!-- attach -->") else "plain"


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--labeled", help="existing labeled rows to keep")
    parser.add_argument("--size", type=int, default=225, help="distinct messages wanted")
    parser.add_argument("--out")
    parser.add_argument("--shapes", default="plain", help="plain, quote, or plain,quote")
    parser.add_argument("--home", default=str(Path("~/.config/symphron").expanduser()))
    parser.add_argument("--transcripts", default=str(Path("~/.claude/projects").expanduser()))
    parser.add_argument("--check", action="store_true", help="assert the quote split, then exit")
    args = parser.parse_args(argv)

    if args.check:
        quote = "<!-- attach -->\n> an earlier turn\n\n推送吧"
        assert split_quote(quote) == ("推送吧", "an earlier turn")
        assert split_quote("推送吧") == ("推送吧", "")
        assert shape_of(quote) == "quote" and shape_of("推送吧") == "plain"
        assert (
            ws(split_quote("<!-- attach -->\n> a card, two lines\n> second line\n\n升")[0]) == "升"
        )
        screen.info("ok")
        return

    if not args.labeled or not args.out:
        parser.error("--labeled and --out are required unless --check")

    shapes = set(args.shapes.split(","))
    unknown = shapes - {"plain", "quote"}
    if unknown or not shapes:
        parser.error(f"unknown --shapes value: {', '.join(sorted(unknown)) or 'empty'}")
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
            shape = shape_of(entry.get("text"))
            if shape not in shapes:
                continue
            candidates.append((record, sha, item, entry, shape))
    candidates.sort(key=lambda c: (c[0], c[1]))

    added, missing_context = 0, 0
    for record, sha, item, entry, shape in candidates:
        if len(rows) >= args.size:
            break
        if sha in have:
            continue
        transcript = transcripts(root, entry.get("session"))
        context = (
            previous_agent_message(transcript, entry.get("message_id")) if transcript else None
        )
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
                "shape": shape,
                "item": item["id"],
                "label_kind": "new_instruction",
                "label_rule": f"record-item:{item['id']}",
                "label_level": item["level"],
                "set": "ext",
                "context": {"previous_agent_message": context} if context else None,
            }
        )
        have.add(sha)
        added += 1

    boundary(rows)
    Path(args.out).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
    from collections import Counter

    screen.info(
        f"wrote {len(rows)} rows ({added} new, {missing_context} without context) to "
        f"{args.out}\nlevels {dict(Counter(row['label_level'] for row in rows))}\nshapes "
        f"{dict(Counter(shape_of(row['text']) for row in rows))}\nsets "
        f"{dict(Counter(row.get('set') for row in rows))}"
    )


def boundary(rows):
    """No row may go out empty, or carry a level the contract does not read."""
    if not rows:
        raise SystemExit("refused: no rows would be written")
    for row in rows:
        if not ws(split_quote(row["text"])[0]):
            raise SystemExit(f"refused: {row['sha256'][:8]} has no words of its own")
        if row["label_level"] not in (
            "goal",
            "constraint",
            "decision",
            "task",
            "question",
            "unrelated",
        ):
            raise SystemExit(f"refused: {row['sha256'][:8]} level {row['label_level']!r}")


if __name__ == "__main__":
    sys.exit(main())
