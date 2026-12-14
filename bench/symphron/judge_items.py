"""Judge samples with the record projection in the input.

Usage: judge_items.py projections.jsonl eval-levels.jsonl out.jsonl [--limit N] [--num-ctx N]
"""

import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # sibling imports under -I
from symphron_judge import ask_ollama, decide

URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen4:35b-a3b-q4_K_M"


def main():
    projections, source, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    limit = None
    num_ctx = 20480
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    if "--num-ctx" in sys.argv:
        num_ctx = int(sys.argv[sys.argv.index("--num-ctx") + 1])

    records = {r["sha256"]: r for r in (json.loads(line) for line in open(projections))}
    rows = [json.loads(line) for line in open(source)]
    if "--check" in sys.argv:
        # The ticket's readiness gate: every row must have a projection and the prompt must fit the
        # context. No model call, so a refused or repeated precheck costs nothing.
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
                ask=lambda s, u: ask_ollama(s, u, URL, MODEL, num_ctx=num_ctx),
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
