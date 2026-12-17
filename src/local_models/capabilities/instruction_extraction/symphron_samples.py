"""Export symphron's stored words as a sample template for the judge evaluation.

Reads a record's words ledger (`$SYMPHRON_HOME/records/<name>/words.jsonl`, default
`~/.config/symphron`), keeps the text as stored (symphron redacts before storing), and writes one
JSON line per message with the fields the judge takes plus empty label fields for the person to
fill. The ledger is append-only and refuses a key with different text, so duplicates only appear
if the same message was stored twice; the export dedups on (record, session, message_id, sha256).

Usage: local-models eval instruction-extraction samples [--home DIR] [--record NAME]... [--out DIR]
       [--selftest]
"""

import argparse
import json
import sys
from pathlib import Path

DEFAULT_HOME = Path("~/.config/symphron")
LABEL_FIELDS = {"kind": None, "target": None, "restate": None, "language": None}


def records(home):
    return sorted(p.parent.name for p in (home / "records").glob("*/words.jsonl"))


def read_ledger(path):
    seen, out = set(), []
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        entry = json.loads(line).get("entry", {})
        key = (entry.get("session"), entry.get("message_id"), entry.get("sha256"))
        if key in seen or "text" not in entry:
            continue
        seen.add(key)
        row = {
            "record": path.parent.name,
            "agent": entry.get("agent"),
            "session": entry.get("session"),
            "message_id": entry.get("message_id"),
            "time": entry.get("timestamp"),
            "sha256": entry.get("sha256"),
            "source": entry.get("source"),
            "origin_class": "control_reply" if entry.get("control") else entry.get("source"),
            "control": entry.get("control"),
            "question": entry.get("question"),
            "text": entry["text"],
        }
        row.update(LABEL_FIELDS)
        out.append(row)
    return out


def selftest():
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        rec = home / "records" / "demo"
        rec.mkdir(parents=True)
        entries = [
            {
                "agent": "claude-code",
                "session": "s1",
                "message_id": "m1",
                "sha256": "a",
                "timestamp": "2026-12-14T09:00:00+08:00",
                "source": "own",
                "text": "第一条",
            },
            {
                "agent": "claude-code",
                "session": "s1",
                "message_id": "m1",
                "sha256": "a",
                "timestamp": "2026-12-14T09:00:00+08:00",
                "source": "own",
                "text": "第一条",
            },
            {
                "agent": "claude-code",
                "session": "s1",
                "message_id": "m2",
                "sha256": "b",
                "timestamp": "2026-12-14T09:01:00+08:00",
                "source": "control",
                "text": "认可",
                "control": "answer",
                "question": "是否认可 C-1 v2",
            },
        ]
        (rec / "words.jsonl").write_text(
            "".join(
                json.dumps({"entry": e, "prev": ""}, ensure_ascii=False) + "\n" for e in entries
            )
        )
        rows = read_ledger(rec / "words.jsonl")
        assert len(rows) == 2, rows
        assert rows[0]["text"] == "第一条" and rows[0]["kind"] is None
        assert rows[1]["origin_class"] == "control_reply" and rows[1]["control"] == "answer"
        assert records(home) == ["demo"]
    print("selftest ok")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--home", default=str(DEFAULT_HOME.expanduser()))
    ap.add_argument("--record", action="append", help="record name; default: every record")
    ap.add_argument("--out", default="build/evidence/symphron-samples")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        selftest()
        return
    home = Path(args.home).expanduser()
    names = args.record or records(home)
    if not names:
        raise SystemExit(f"no words ledger under {home}/records")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name in names:
        rows = read_ledger(home / "records" / name / "words.jsonl")
        path = out / f"{name}.jsonl"
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
        control = sum(1 for r in rows if r["origin_class"] == "control_reply")
        print(f"{name}: {len(rows)} messages ({control} control replies) -> {path}")


if __name__ == "__main__":
    sys.exit(main())
