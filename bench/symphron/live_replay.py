"""Replay the newest real messages through symphron's own judge path.

Copies the real symphron home into a scratch directory, points its `[judge]` table at the
sidecar, and for each of the newest N person messages builds the change's exact payload, runs
the sidecar, and appends the proposal to the scratch ledger. The real home is never written.

A live Stop reads one transcript per turn; a replay of a hundred messages must not scan a
several-hundred-megabyte transcript a hundred times. Each session's transcript is read once and
each sampled message is cut, with the assistant line just before it, into a two-line slice that
`claude_code_previous_message` reads exactly as it reads the original. A message whose
transcript cannot be found keeps a null context and is counted, not dropped.

Usage: PYTHONPATH=<symphron>/src python3.14 live_replay.py [--limit N] [--check]
       [--sidecar PATH] [--timeout SECONDS] [--out DIR] [--home DIR]
"""

import argparse
import json
import os
import shutil
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

src = os.environ.get("SYMPHRON_SRC")
if src:
    sys.path.insert(0, src)

# imported after SYMPHRON_SRC is on the path, so a worktree's code can be replayed
from symphron.delivery import judge  # noqa: E402
from symphron.extraction import Message  # noqa: E402
from symphron.record import records  # noqa: E402

DEFAULT_HOME = Path.home() / ".config" / "symphron"
DEFAULT_SIDECAR = Path(__file__).resolve().parent / "symphron_judge.py"
DEFAULT_OUT = Path.home() / "projects" / "local-models" / "build" / "evidence" / "symphron-live-trial"
TRANSCRIPTS = Path.home() / ".claude" / "projects"
STAMP = "%Y-%m-%dT%H:%M:%S.%fZ"
JUDGE_TABLE = (
    '\n[judge]\ncommand = "{python}"\n'
    'args = ["{sidecar}", "--timeout", "{timeout}"]\ntimeout_seconds = {timeout}\n'
)


def entries(path):
    if not path.exists():
        return []
    return [json.loads(line)["entry"] for line in path.open() if line.strip()]


def persons(home, today):
    """Every own message of every record, newest first, as (record, entry)."""
    rows = []
    for record in records(home, today):
        for entry in entries(record["ledgers"] / "words.jsonl"):
            if entry.get("agent") != "claude-code" or entry.get("source") != "own":
                continue
            rows.append((record, entry))
    rows.sort(key=lambda pair: pair[1].get("timestamp") or "", reverse=True)
    return rows


def message_of(entry):
    return Message(
        source=entry["source"],
        text=entry["text"],
        sha256=entry["sha256"],
        agent=entry["agent"],
        session=entry["session"],
        message_id=entry["message_id"],
        timestamp=entry["timestamp"],
        evidence=entry.get("evidence") or "",
        control=entry.get("control"),
        question=entry.get("question"),
    )


def session_file(session):
    for folder in TRANSCRIPTS.iterdir() if TRANSCRIPTS.exists() else ():
        candidate = folder / f"{session}.jsonl"
        if candidate.exists():
            return candidate
    return None


def slices(rows, folder):
    """One pass per session transcript; each wanted message becomes a two-line file holding the
    assistant record just before it and the message's own record, which is what the live reader
    sees. Returns message_id -> slice path."""
    folder.mkdir(parents=True, exist_ok=True)
    wanted = {}
    for _, entry in rows:
        wanted.setdefault(entry["session"], set()).add(entry["message_id"])
    found = {}
    for session, ids in wanted.items():
        path = session_file(session)
        if path is None:
            continue
        last = None
        with path.open("rb") as lines:
            for line in lines:
                if not line.strip():
                    continue
                if b'"assistant"' in line[:200]:
                    last = line
                    continue
                if not ids or b'"user"' not in line[:200]:
                    continue
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                uid = record.get("uuid") if isinstance(record, dict) else None
                if record.get("type") == "user" and uid in ids:
                    target = folder / f"{uid}.jsonl"
                    target.write_bytes((last or b"") + line)
                    found[uid] = target
                    ids.discard(uid)
        ids.clear()
    return found


def scratch_home(source, target, sidecar, timeout):
    """A copy of the real home whose configuration names the judge; the original is untouched."""
    if target.exists():
        shutil.rmtree(target)
    (target / "records").mkdir(parents=True)
    shutil.copy2(source / "config.toml", target / "config.toml")
    for record in (source / "records").iterdir():
        shutil.copytree(record, target / "records" / record.name)
    with (target / "config.toml").open("a") as f:
        f.write(JUDGE_TABLE.format(python=sys.executable, sidecar=sidecar, timeout=timeout))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--home", type=Path, default=DEFAULT_HOME)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--sidecar", type=Path, default=DEFAULT_SIDECAR)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--timeout", type=float, default=120)
    parser.add_argument("--check", action="store_true", help="build every payload, call no model")
    options = parser.parse_args()

    today = datetime.now(UTC).date()
    day = options.out / today.isoformat()
    home = day / "home"
    rows = persons(options.home, today)[: options.limit]
    if not rows:
        raise SystemExit("no own messages in the real home")
    print(f"{len(rows)} messages, newest {rows[0][1]['timestamp']}", flush=True)

    cut = slices(rows, day / "slices")
    missing = sum(1 for _, entry in rows if entry["message_id"] not in cut)
    print(f"slices: {len(cut)} with a transcript, {missing} without", flush=True)

    if options.check:
        for record, entry in rows:
            path = cut.get(entry["message_id"])
            try:
                judge._payload(
                    record, entry["session"], message_of(entry), path or Path("/nonexistent")
                )
            except Exception as error:  # noqa: BLE001 - a check reports and goes on
                raise SystemExit(f"payload fails for {entry['message_id']}: {error}") from error
        print("check ok: every payload builds")
        return

    scratch_home(options.home, home, str(options.sidecar), int(options.timeout))
    table = records(home, today)
    by_name = {record["name"]: record for record in table}
    seconds_path = day / "seconds.jsonl"
    seconds_path.parent.mkdir(parents=True, exist_ok=True)
    started = time.time()
    judged = 0
    for record, entry in rows:
        target = by_name[record["name"]] | {"ledgers": home / "records" / record["name"]}
        message = message_of(entry)
        begin = time.monotonic()
        judge.propose(
            home,
            target,
            entry["session"],
            [message],
            cut.get(entry["message_id"]) or Path("/nonexistent"),
            time.monotonic() + options.timeout + 60,
            datetime.now(UTC).strftime(STAMP),
        )
        took = round(time.monotonic() - begin, 2)
        proposals = entries(home / "records" / record["name"] / "proposals.jsonl")
        answer = proposals[-1]["answer"] if proposals else {"kind": "none"}
        with seconds_path.open("a") as out:
            out.write(
                json.dumps(
                    {
                        "record": record["name"],
                        "message_id": entry["message_id"],
                        "sha256": entry["sha256"],
                        "time": entry["timestamp"],
                        "context": entry["message_id"] in cut,
                        "kind": answer.get("kind"),
                        "abstain_reason": answer.get("abstain_reason"),
                        "seconds": took,
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
        judged += 1
        elapsed = time.time() - started
        print(
            f"{judged}/{len(rows)} {answer.get('kind')} {took}s"
            f" (avg {elapsed / judged:.1f}s) {entry['sha256'][:8]}",
            flush=True,
        )
        if judged == 3:
            first = [json.loads(line) for line in seconds_path.open()]
            if all(
                row.get("kind") == "ambiguous" and "deadline" not in (row.get("abstain_reason") or "")
                for row in first
            ):
                raise SystemExit("first three abstained for a non-deadline reason: stop and inspect")

    kinds = {}
    times = []
    for line in seconds_path.open():
        row = json.loads(line)
        kinds[row["kind"]] = kinds.get(row["kind"], 0) + 1
        times.append(row["seconds"])
    times.sort()
    p50 = times[len(times) // 2]
    p90 = times[int(len(times) * 0.9) - 1] if len(times) > 1 else times[0]
    over10 = sum(1 for t in times if t > 10)
    print(f"kinds: {kinds}")
    print(f"seconds: p50 {p50} p90 {p90} max {times[-1]} over_10s {over10}/{len(times)}")
    print(f"home: {home}")
    print(f"seconds: {seconds_path}")


if __name__ == "__main__":
    main()
