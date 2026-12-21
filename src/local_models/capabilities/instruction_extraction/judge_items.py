"""Judge samples with the record projection in the input.

Usage: local-models eval instruction-extraction judge projections.jsonl eval-levels.jsonl out.jsonl
       [--limit N] [--num-ctx N] [--model NAME] [--stop-after-slow N] [--check]
"""

import argparse
import json
import os
import sys
import time

from local_models.capabilities.instruction_extraction.judge import (
    DEFAULT_MODEL,
    DEFAULT_TIMEOUT,
    DEFAULT_URL,
    NUM_CTX,
    RUNNER_OPTIONS,
    THINK,
    ask_ollama,
    decide,
)
from local_models.capabilities.instruction_extraction.ledgers import failed_call, read_jsonl
from local_models.core import screen


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("projections")
    ap.add_argument("source")
    ap.add_argument("out")
    ap.add_argument("--limit", type=int)
    ap.add_argument(
        "--num-ctx",
        type=int,
        help="send only this context and no runner options (another model's runs); by default the "
        "batch sends the sidecar's own set, so it measures what ships and Ollama does not "
        "reload the runner it shares with Hindsight",
    )
    ap.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help="another model on the same Ollama, e.g. qwen4:35b-a3b-q4_K_M",
    )
    ap.add_argument(
        "--stop-after-slow",
        type=int,
        metavar="N",
        help=f"stop once N answers took over {DEFAULT_TIMEOUT} seconds, the sidecar's limit",
    )
    ap.add_argument(
        "--check",
        action="store_true",
        help="readiness gate: every row projected, prompt inside the budget; no model call",
    )
    args = ap.parse_args(argv)
    projections, source, out_path = args.projections, args.source, args.out
    limit = args.limit
    num_ctx, think, extra = (
        (args.num_ctx, None, None) if args.num_ctx else (NUM_CTX, THINK, RUNNER_OPTIONS)
    )

    records = {r["sha256"]: r for r in read_jsonl(projections)}
    rows = read_jsonl(source)
    if args.check:
        # The ticket's readiness gate. No model call, so a refused or repeated precheck costs
        # nothing.
        missing = [r["sha256"][:8] for r in rows if r["sha256"] not in records]
        if missing:
            raise SystemExit(f"check failed: rows without a projection {missing[:5]}")
        widest = max(
            (len(json.dumps(records[r["sha256"]]["items"], ensure_ascii=False)) for r in rows),
            default=0,
        )
        if widest > 40000:
            raise SystemExit(
                f"check failed: widest projection {widest} chars, above the prompt budget"
            )
        screen.info(
            f"check ok: {len(rows)} rows projected, widest items {widest} chars, num_ctx {num_ctx}"
        )
        return
    if limit:
        rows = rows[:limit]
    # Resume: a run stopped by host pressure keeps its rows, and the next attempt adds the rest
    # without repeating any (the file is append-only and one row per sample). A row whose model
    # call failed is not done: it is judged again.
    done = set()
    if os.path.exists(out_path):
        done = {row["sample"]["sha256"] for row in read_jsonl(out_path) if not failed_call(row)}
    rows = [row for row in rows if row["sha256"] not in done]
    if not rows:
        screen.info(f"nothing left: all samples already judged in {out_path}")
        return
    screen.info(f"resuming: {len(done)} judged already, {len(rows)} to go")
    slow = 0
    with open(out_path, "a") as out:
        for row in rows:
            projected = records[row["sha256"]]
            payload = {
                "message": {
                    "text": row["text"],
                    "agent": row["agent"],
                    "origin_class": row["origin_class"],
                    "control": row.get("control"),
                    "question": row.get("question"),
                },
                "record": {"items": projected["items"], "last_restated": None},
                "context": row.get("context"),
            }
            start = time.monotonic()
            result = decide(
                payload,
                ask=lambda s, u: ask_ollama(
                    s, u, DEFAULT_URL, args.model, num_ctx=num_ctx, think=think, extra=extra
                ),
            )
            result["seconds"] = round(time.monotonic() - start, 2)
            result["sample"] = {
                key: row[key]
                for key in (
                    "record",
                    "agent",
                    "session",
                    "message_id",
                    "time",
                    "source",
                    "origin_class",
                    "sha256",
                )
            }
            result["excluded"] = projected["excluded"]
            result["items_given"] = len(projected["items"])
            out.write(json.dumps(result, ensure_ascii=False) + "\n")
            out.flush()
            slow += result["seconds"] > DEFAULT_TIMEOUT
            if args.stop_after_slow and slow >= args.stop_after_slow:
                screen.info(
                    f"stopped: {slow} answers over {DEFAULT_TIMEOUT} seconds, the rest are not "
                    f"judged"
                )
                return
            screen.info(
                " ".join(
                    str(x)
                    for x in [
                        row["sha256"][:8],
                        len(row["text"]),
                        result["kind"],
                        (result.get("target") or {}).get("entry"),
                        result["seconds"],
                    ]
                )
            )


if __name__ == "__main__":
    sys.exit(main())
