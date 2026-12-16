"""Judge samples with the record projection in the input.

Usage: judge_items.py projections.jsonl eval-levels.jsonl out.jsonl
       [--limit N] [--num-ctx N] [--model NAME] [--no-think] [--stop-after-slow N] [--check]
"""

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sibling imports under -I
from symphron_judge import ask_ollama, decide

URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen4:35b-a3b-q4_K_M"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("projections")
    ap.add_argument("source")
    ap.add_argument("out")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--num-ctx", type=int, default=20480)
    ap.add_argument("--model", default=MODEL, help="another model on the same Ollama, e.g. qwen3.8:27b-q4_K_M")
    ap.add_argument("--no-think", action="store_true", help="send think=false, as Hindsight's own calls do")
    ap.add_argument("--draft-num-predict", type=int,
                    help="match Hindsight's own calls; a different value makes Ollama reload the runner")
    ap.add_argument("--stop-after-slow", type=int, metavar="N",
                    help="stop once N answers took over 8 seconds, the sidecar's limit")
    ap.add_argument("--check", action="store_true",
                    help="readiness gate: every row projected, prompt inside the budget; no model call")
    args = ap.parse_args()
    projections, source, out_path = args.projections, args.source, args.out
    limit, num_ctx = args.limit, args.num_ctx
    think = False if args.no_think else None

    records = {r["sha256"]: r for r in (json.loads(line) for line in open(projections))}
    rows = [json.loads(line) for line in open(source)]
    if args.check:
        # The ticket's readiness gate. No model call, so a refused or repeated precheck costs nothing.
        missing = [r["sha256"][:8] for r in rows if r["sha256"] not in records]
        if missing:
            raise SystemExit(f"check failed: rows without a projection {missing[:5]}")
        widest = max(len(json.dumps(records[r["sha256"]]["items"], ensure_ascii=False)) for r in rows)
        if widest > 40000:
            raise SystemExit(f"check failed: widest projection {widest} chars, above the prompt budget")
        print(f"check ok: {len(rows)} rows projected, widest items {widest} chars, num_ctx {num_ctx}")
        return
    if limit:
        rows = rows[:limit]
    # Resume: a run stopped by host pressure keeps its rows, and the next attempt adds the rest
    # without repeating any (the file is append-only and one row per sample).
    done = set()
    if os.path.exists(out_path):
        done = {json.loads(line)["sample"]["sha256"] for line in open(out_path) if line.strip()}
    rows = [row for row in rows if row["sha256"] not in done]
    if not rows:
        print(f"nothing left: all samples already judged in {out_path}")
        return
    print(f"resuming: {len(done)} judged already, {len(rows)} to go", flush=True)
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
            start = time.time()
            result = decide(
                payload,
                ask=lambda s, u: ask_ollama(s, u, URL, args.model, num_ctx=num_ctx, think=think,
                                            extra={"draft_num_predict": args.draft_num_predict}
                                            if args.draft_num_predict else None),
            )
            result["seconds"] = round(time.time() - start, 2)
            result["sample"] = {
                key: row[key]
                for key in ("record", "agent", "session", "message_id", "time", "source", "origin_class", "sha256")
            }
            result["excluded"] = projected["excluded"]
            result["items_given"] = len(projected["items"])
            out.write(json.dumps(result, ensure_ascii=False) + "\n")
            out.flush()
            slow += result["seconds"] > 8
            if args.stop_after_slow and slow >= args.stop_after_slow:
                print(f"stopped: {slow} answers over 8 seconds, the rest are not judged", flush=True)
                return
            print(
                row["sha256"][:8],
                len(row["text"]),
                result["kind"],
                (result.get("target") or {}).get("entry"),
                result["seconds"],
                flush=True,
            )


if __name__ == "__main__":
    main()
