"""Replay the newest real messages through symphron's own judge path.

Copies the real symphron home into a scratch directory, points its `[judge]` table at the
sidecar, and for each of the newest N person messages builds the change's exact payload, runs
the sidecar, and appends the proposal to the scratch ledger. The real home is never written.

A live Stop reads one transcript per turn; a replay of a hundred messages must not scan a
several-hundred-megabyte transcript a hundred times. Each session's transcript is read once and
each sampled message is cut, with the assistant line just before it, into a two-line slice that
`claude_code_previous_message` reads exactly as it reads the original. A message whose
transcript cannot be found keeps a null context and is counted, not dropped.

SYMPHRON_SRC must name the source of symphron 0.5.0: 0.6.0 dropped the `messages` argument of
`judge.propose`, which this replay passes, and 0.7.0 removed the module.

Usage: SYMPHRON_SRC=<symphron>/src local-models eval instruction-extraction live-replay
       [--limit N] [--check]
       [--sidecar PATH] [--timeout SECONDS] [--out DIR] [--home DIR]
"""

import argparse
import collections
import importlib
import json
import math
import os
import re
import shutil
import sys
import time
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

from local_models.capabilities.instruction_extraction.judge import (
    DEFAULT_MODEL,
    DEFAULT_URL,
    LOAD_TIMEOUT,
    NotReady,
    load_request,
    ready,
)
from local_models.capabilities.instruction_extraction.ledgers import read_jsonl
from local_models.core import paths, screen


class Symphron:
    """symphron's own modules, from SYMPHRON_SRC when set, so a worktree can be replayed."""

    def __init__(self, src=None):
        src = src if src is not None else os.environ.get("SYMPHRON_SRC")
        if src and src not in sys.path:
            sys.path.insert(0, src)
        self.judge = importlib.import_module("symphron.delivery.judge")
        self.Message = importlib.import_module("symphron.extraction").Message
        self.criteria = importlib.import_module("symphron.extraction.extraction")._criteria
        self.records = importlib.import_module("symphron.record").records


symphron = None

DEFAULT_HOME = Path.home() / ".config" / "symphron"
DEFAULT_SIDECAR = Path(__file__).resolve().parent / "judge.py"
DEFAULT_OUT = Path(paths.evidence("symphron-live-trial"))
TRANSCRIPTS = Path.home() / ".claude" / "projects"
STAMP = "%Y-%m-%dT%H:%M:%S.%fZ"
# assistant records kept before each message: enough to pass the reader's unshown and
# synthetic filters and still reach the last turn that shows text
CANDIDATES = 8
JUDGE_TABLE = (
    '\n[judge]\ncommand = "{python}"\n'
    'args = ["{sidecar}", "--timeout", "{timeout}"]\ntimeout_seconds = {timeout}\n'
)
MARKER = ".live-replay-home"
TABLE_HEADER = re.compile(r"^\s*\[{1,2}\s*[A-Za-z0-9_.\"'-]+\s*\]{1,2}\s*(?:#.*)?$")
JUDGE_HEADER = re.compile(r"^\s*\[{1,2}\s*judge(?:\s*\.|\s*\]|\s*\.\])")


# The sidecar abstains while its model is not loaded, by design, and the night job unloads that
# model whenever its slice yields to a waiting ticket, this replay's own included (2026-12-16 13:48:
# the first three messages abstained 3 s before the warm-up finished). A replay measures the
# judgment, so before each message it waits for the model and records how long it waited.
LOAD_WAIT = 180


def wait_loaded():
    start = time.monotonic()
    endpoint, body = load_request(DEFAULT_URL, DEFAULT_MODEL)
    request = urllib.request.Request(
        endpoint, data=body.encode(), headers={"Content-Type": "application/json"}
    )
    while True:
        try:
            ready(DEFAULT_URL, DEFAULT_MODEL)
            # /api/ps may list a model whose load is still running; the same load request
            # returns at once when ready and blocks until then, so its time is not judgment.
            urllib.request.urlopen(request, timeout=LOAD_TIMEOUT).read()
            break
        except (NotReady, OSError) as why:  # OSError: Ollama slow to answer its status
            if time.monotonic() - start > LOAD_WAIT:
                raise SystemExit(f"model not loaded after {LOAD_WAIT} s: {why}") from None
        time.sleep(3)
    return round(time.monotonic() - start, 2)


def entries(path):
    if not path.exists():
        return []
    return [row["entry"] for row in read_jsonl(path)]


def run_path(day, name, suffix):
    """This run's path under `day`; a later run the same day gets the next free name."""
    path, n = day / f"{name}{suffix}", 2
    while path.exists():
        path = day / f"{name}-{n}{suffix}"
        n += 1
    return path


def run_ledger(day):
    return run_path(day, "seconds", ".jsonl")


def p90(times):
    return times[math.ceil(0.9 * len(times)) - 1]


def persons(home, today):
    """Every own message of every record, newest first, as (record, entry)."""
    rows = []
    for record in symphron.records(home, today):
        for entry in entries(record["ledgers"] / "words.jsonl"):
            if entry.get("agent") != "claude-code" or entry.get("source") != "own":
                continue
            rows.append((record, entry))
    rows.sort(key=lambda pair: pair[1].get("timestamp") or "", reverse=True)
    return rows


def message_of(entry):
    return symphron.Message(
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
    """One pass per session transcript; each wanted message becomes a small file holding the last
    few assistant records that carry text or a control call, then the message's own record. The live
    reader takes the last assistant record with shown text before the message, which is often
    several records back (the one just before is usually a bare tool call), so a slice keeps
    enough candidates for symphron's own reader to apply its filters and choose. Returns
    message_id -> slice path."""
    folder.mkdir(parents=True, exist_ok=True)
    # the control calls the reader counts as an agent turn, named by symphron's own criteria
    controls = [
        f'"name":"{c["tool"]}"'.encode() for c in symphron.criteria("claude-code")["control"]
    ]
    wanted = {}
    for _, entry in rows:
        wanted.setdefault(entry["session"], set()).add(entry["message_id"])
    found = {}
    for session, ids in wanted.items():
        path = session_file(session)
        if path is None:
            continue
        recent = collections.deque(maxlen=CANDIDATES)
        marks = {i.encode(): i for i in ids}
        with path.open("rb") as lines:
            for line in lines:
                if not ids:
                    break
                # a byte test picks the lines worth parsing; the parsed type decides, because a
                # record's field order (and so where "type" sits in the line) is not fixed
                target = next((i for b, i in marks.items() if b in line), None)
                candidate = b'"type":"text"' in line or any(name in line for name in controls)
                if target is None and not candidate:
                    continue
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(record, dict):
                    continue
                if record.get("type") == "user" and record.get("uuid") in ids:
                    uid = record["uuid"]
                    out = folder / f"{uid}.jsonl"
                    out.write_bytes(b"".join(recent) + line)
                    found[uid] = out
                    ids.discard(uid)
                    marks.pop(uid.encode(), None)
                elif record.get("type") == "assistant" and candidate:
                    recent.append(line)
        ids.clear()
    return found


def scratch_home(source, target, sidecar, timeout):
    """A copy of the real home whose configuration names the judge; the original is untouched."""
    if target.exists():
        if not (target / MARKER).is_file():
            raise SystemExit(f"refusing to delete {target}: no replay marker {MARKER} there")
        shutil.rmtree(target)
    (target / "records").mkdir(parents=True)
    (target / MARKER).write_text("written by instruction_extraction/live_replay.py\n")
    # the real configuration may name a judge already; the copy names only this replay's
    kept, inside = [], False
    for line in (source / "config.toml").read_text(encoding="utf-8").splitlines():
        if TABLE_HEADER.match(line):
            inside = bool(JUDGE_HEADER.match(line))
        if not inside:
            kept.append(line)
    (target / "config.toml").write_text("\n".join(kept) + "\n", encoding="utf-8")
    for record in (source / "records").iterdir():
        if not record.is_dir():
            continue
        shutil.copytree(
            record,
            target / "records" / record.name,
            ignore=shutil.ignore_patterns(".DS_Store"),
        )
        # proposals the live hook already wrote are not this replay's: the ledger goes with its
        # chain head and any uncommitted batch, or every append here would be refused
        for name in ("proposals.jsonl", "proposals.jsonl.head", "proposals.jsonl.uncommitted"):
            (target / "records" / record.name / name).unlink(missing_ok=True)
    with (target / "config.toml").open("a") as f:
        f.write(JUDGE_TABLE.format(python=sys.executable, sidecar=sidecar, timeout=timeout))


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--home", type=Path, default=DEFAULT_HOME)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--sidecar", type=Path, default=DEFAULT_SIDECAR)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--timeout", type=float, default=120)
    parser.add_argument("--check", action="store_true", help="build every payload, call no model")
    parser.add_argument(
        "--same-as", type=Path, help="replay exactly the messages of an earlier run's ledger"
    )
    options = parser.parse_args(argv)
    if options.limit < 1:
        parser.error("--limit must be at least 1")
    if options.timeout <= 0:
        parser.error("--timeout must be positive")
    global symphron
    symphron = Symphron()

    today = datetime.now(UTC).date()
    day = options.out / today.isoformat()
    home = run_path(day, "home", "")
    rows = persons(options.home, today)
    if options.same_as:
        wanted = {row["message_id"] for row in read_jsonl(options.same_as)}
        rows = [pair for pair in rows if pair[1]["message_id"] in wanted]
        # A ledger may hold one message twice, so distinct ids are compared, not rows.
        found = {pair[1]["message_id"] for pair in rows}
        if found != wanted:
            raise SystemExit(f"--same-as names {len(wanted)} messages, {len(found)} found")
    else:
        rows = rows[: options.limit]
    if not rows:
        raise SystemExit("no own messages in the real home")
    screen.info(f"{len(rows)} messages, newest {rows[0][1]['timestamp']}")

    cut = slices(rows, day / "slices")
    missing = sum(1 for _, entry in rows if entry["message_id"] not in cut)
    screen.info(f"slices: {len(cut)} with a transcript, {missing} without")

    scratch_home(options.home, home, str(options.sidecar), int(options.timeout))
    table = symphron.records(home, today)
    if options.check:
        failures = []
        for record, entry in rows:
            path = cut.get(entry["message_id"])
            try:
                symphron.judge._payload(
                    record, entry["session"], message_of(entry), path or Path("/nonexistent")
                )
            except Exception as error:  # noqa: BLE001 - a check reports every failing payload
                failures.append(f"{entry['message_id']}: {type(error).__name__}: {error}")
        if failures:
            raise SystemExit("payload fails:\n" + "\n".join(failures))
        screen.info(f"check ok: every payload builds; scratch home reads {len(table)} records")
        return

    by_name = {record["name"]: record for record in table}
    seconds_path = run_ledger(day)
    seconds_path.parent.mkdir(parents=True, exist_ok=True)
    started = time.time()
    judged = 0
    for record, entry in rows:
        target = by_name[record["name"]] | {"ledgers": home / "records" / record["name"]}
        message = message_of(entry)
        ledger = home / "records" / record["name"] / "proposals.jsonl"
        before = len(entries(ledger))
        waited = wait_loaded()
        begin = time.monotonic()
        symphron.judge.propose(
            home,
            target,
            entry["session"],
            [message],
            cut.get(entry["message_id"]) or Path("/nonexistent"),
            time.monotonic() + options.timeout + 60,
            datetime.now(UTC).strftime(STAMP),
        )
        took = round(time.monotonic() - begin, 2)
        proposals = entries(ledger)
        if len(proposals) != before + 1:
            # propose() swallows a refused append by design; a replay must not
            raise SystemExit(f"no proposal stored for {entry['message_id']} in {ledger}")
        answer = proposals[-1]["answer"]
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
                        "waited_for_model": waited,
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
        judged += 1
        elapsed = time.time() - started
        screen.info(
            f"{judged}/{len(rows)} {answer.get('kind')} {took}s (avg {elapsed / judged:.1f}s) "
            f"{entry['sha256'][:8]}"
        )
        if judged == 3:
            first = read_jsonl(seconds_path)
            if all(
                row.get("kind") == "ambiguous"
                and "deadline" not in (row.get("abstain_reason") or "")
                for row in first
            ):
                raise SystemExit(
                    "first three abstained for a non-deadline reason: stop and inspect"
                )

    kinds = {}
    times = []
    for row in read_jsonl(seconds_path):
        kinds[row["kind"]] = kinds.get(row["kind"], 0) + 1
        times.append(row["seconds"])
    times.sort()
    p50 = times[len(times) // 2]
    p90_value = p90(times)
    over10 = sum(1 for t in times if t > 10)
    screen.info(f"kinds: {kinds}")
    screen.info(
        f"seconds: p50 {p50} p90 {p90_value} max {times[-1]} over_10s {over10}/{len(times)}"
    )
    screen.info(f"home: {home}")
    screen.info(f"seconds: {seconds_path}")


if __name__ == "__main__":
    sys.exit(main())
