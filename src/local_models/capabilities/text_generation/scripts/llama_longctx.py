"""Long-context needle test of one llama.cpp GGUF package through llama-server.

Builds needle prompts as the Ollama `long-context` probe does, for `--ctx` tokens (131072 by
default, the 128K point the 2026-12-09 Ollama long-context record measured), from
`fixtures/long-context-filler.json`. Unlike the probe, which sizes at a fixed ratio, the body
holds `ctx` tokens of the model's own tokenizer, sized from the characters per token that the
server's `/tokenize` gives for the filler, with a sentence per needle, five single needles at 0,
10, 50, 90 and 99 percent of the text, then ten needles spread evenly and a question asking for
all of them. As the probe does, the server's window is
`ctx + 32768` tokens, so the prompt, the chat template and the answer fit.
Each prompt is a user message on `/v1/chat/completions` with thinking off and temperature 0.
Rows are appended to a stamped JSONL file under `build/evidence/text-generation/` and the
summary JSON and server log sit beside it; the watchdog stops the server at the host's memory
stop line.

Usage: local-models eval text-generation llama-long-context <model> [--ctx N] [--port N]
[--only NAME]
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import argparse
import hashlib
import json
import re
import time
from datetime import UTC, datetime

import llama_smoke as harness

from local_models.core import fixtures, screen

CTX = 131072
HEADROOM = 32768  # the probe's num_ctx is CTX + 32768
EDGE_POSITIONS = (0.0, 0.1, 0.5, 0.9, 0.99)
EDGE_QUESTION = "上面这段文字里提到的仓库编号是什么？只输出编号本身。"
MULTI_QUESTION = (
    "上面这段文字里一共出现了哪些仓库编号（形如 ZQ-Nxx-xxxx）？"
    "把找到的全部列出，每行一个，不要解释。"
)
CODE = re.compile(r"ZQ-[A-Za-z0-9-]+")
PATTERN = "ZQ-Nxx-xxxx"  # the form the ten-needle question names; repeating it invents nothing


def needle_text(filler: str, chars: int, needles: list[tuple[float, str]]) -> str:
    """The filler cut to `chars`, with one sentence per needle inserted from the end backwards."""
    body = (filler * (chars // len(filler) + 1))[:chars]
    for pos, code in sorted(needles, key=lambda item: -item[0]):
        index = int(len(body) * pos)
        body = body[:index] + f"内部仓库编号 {code}，请记住。" + body[index:]
    return body


def chars_per_token(base: str, filler: str) -> float:
    """Characters per token of the filler in the served model's tokenizer, from `/tokenize`."""
    sample = filler * 100
    tokens = harness.post(base, "/tokenize", {"content": sample}, 60).get("tokens")
    if not isinstance(tokens, list) or not tokens:
        raise ValueError("no tokens returned")
    return len(sample) / len(tokens)


def cases(filler: str, ctx: int, per_token: float):
    """Each case: name, position (None for ten needles), prompt text, codes, question, cap."""
    chars = int(ctx * per_token)
    for pos in EDGE_POSITIONS:
        code = f"ZQ-EDGE-{int(pos * 100):02d}"
        text = needle_text(filler, chars, [(pos, code)])
        yield f"edge-{int(pos * 100):02d}", pos, text, [code], EDGE_QUESTION, 160
    codes = [f"ZQ-N{i:02d}-{4000 + i}" for i in range(10)]
    needles = list(zip([(i + 0.5) / 10 for i in range(10)], codes, strict=True))
    yield (
        "multi-10",
        None,
        needle_text(filler, chars, needles),
        codes,
        MULTI_QUESTION,
        200,
    )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="llama-long-context",
        description="Needle test of one llama.cpp GGUF package at a long context.",
    )
    parser.add_argument("model", help="catalog model name whose runtime is llama-cpp")
    parser.add_argument("--ctx", type=int, default=CTX, help="context size in tokens")
    parser.add_argument("--port", type=int, default=0, help="port to serve on; default a free one")
    parser.add_argument("--only", help="run only this case, for example multi-10")
    args = parser.parse_args(argv)

    target = harness.resolve(args.model)
    model = target["model"]
    filler = fixtures.load("long-context-filler")["filler"]
    if not filler:
        raise SystemExit("fixtures/long-context-filler.json: empty filler")
    if args.only is not None:
        known = [name for name, *_ in cases(filler, 0, 1.0)]
        if args.only not in known:
            parser.error(f"--only: {args.only!r} is not one of {', '.join(known)}")
    harness.OUT.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    stem = f"llama-longctx-{args.model}-{stamp}"
    log = harness.OUT / f"{stem}.log"
    rows_path = harness.OUT / f"{stem}.rows.jsonl"
    report = harness.OUT / f"{stem}.json"
    rows_path.write_text("")

    record = {
        "model": args.model,
        "revision": model.revision,
        "licence": model.licence,
        "server_version": "",
        "command": [],
        "context": args.ctx,
        "window": args.ctx + HEADROOM,
        "filler_sha256": hashlib.sha256(filler.encode()).hexdigest(),
        "chars_per_token": None,
        "sources": harness.sources(__file__, harness.__file__),
        "started": datetime.now(UTC).isoformat(timespec="seconds"),
        "only": args.only,
        "load_seconds": None,
        "cases": [],
        "peak_rss_bytes": None,
        "swap_peak_mib": None,
        "kill_reason": "",
        "exit": None,
    }
    answered = 0
    with harness.serving(target, args.ctx + HEADROOM, args.port, log) as run:
        record["server_version"] = run["server_version"]
        record["command"] = run["command"]
        record["load_seconds"] = run["load_seconds"]
        if run["load_seconds"] is not None:
            try:
                record["chars_per_token"] = chars_per_token(run["base"], filler)
            except Exception as error:
                harness.close_body(error)
                record["error"] = f"/tokenize: {error}"
        if run["load_seconds"] is not None and not record.get("error"):
            screen.info(
                f"loaded {args.model} in {record['load_seconds']}s on {run['base']} "
                f"ctx={args.ctx} chars/token={record['chars_per_token']:.3f}"
            )
            per_token = record["chars_per_token"]
            for name, pos, text, codes, question, max_tokens in cases(filler, args.ctx, per_token):
                if args.only is not None and name != args.only:
                    continue
                prompt = text + "\n\n" + question
                try:
                    data, wall = harness.ask(
                        run["base"],
                        model.id,
                        prompt,
                        None,
                        False,
                        max_tokens=max_tokens,
                        temperature=0.0,
                    )
                except Exception as error:
                    harness.append_row(
                        rows_path,
                        {
                            "name": name,
                            "prompt_chars": len(prompt),
                            "error": str(error),
                        },
                    )
                    harness.close_body(error)
                    screen.error(f"{name}: ERROR {error}")
                    if run["state"]["kill_reason"] or run["child"].poll() is not None:
                        break
                    continue
                answered += 1
                reply = harness.parsed(data)
                answer = reply["answer"]
                row = {
                    "name": name,
                    "position": pos,
                    "prompt_chars": len(prompt),
                    "wall_seconds": round(wall, 1),
                    "rss_bytes": harness.rss_bytes(run["child"].pid),
                    **reply,
                }
                if pos is None:
                    found = [code for code in codes if code in answer]
                    row["codes"] = codes
                    row["found"] = len(found)
                    row["missing"] = [code for code in codes if code not in found]
                    row["invented"] = sorted(set(CODE.findall(answer)) - set(codes) - {PATTERN})
                    summary = f"found={len(found)}/{len(codes)}"
                else:
                    row["code"] = codes[0]
                    row["hit"] = codes[0] in answer
                    summary = f"hit={row['hit']}"
                harness.append_row(rows_path, row)
                screen.info(
                    f"{name}: prompt={row['prompt_tokens']}tok "
                    f"{harness.rate(row['prompt_per_second'])}tok/s wall={row['wall_seconds']}s "
                    f"{summary} ans={answer.strip()[:60]!r}"
                )
    record["swap_peak_mib"] = round(run["state"]["swap_peak_mib"], 1)
    record["kill_reason"] = run["state"]["kill_reason"]
    record["exit"] = run["exit"]

    rows = [json.loads(line) for line in rows_path.read_text().splitlines() if line.strip()]
    rss_values = [row["rss_bytes"] for row in rows if row.get("rss_bytes") is not None]
    record["cases"] = rows
    record["peak_rss_bytes"] = max(rss_values) if rss_values else None
    report.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    peak = record["peak_rss_bytes"]
    peak_text = f"{peak / 2**30:.1f}GiB" if peak is not None else "?"
    screen.info(
        f"load={record['load_seconds']}s peak_rss={peak_text} "
        f"swap_peak={record['swap_peak_mib']}MiB kill_reason={record['kill_reason'] or 'none'} "
        f"exit={record['exit']} report={report}"
    )
    if record["load_seconds"] is None:
        why = record["kill_reason"] or f"exited {record['exit']}"
        raise SystemExit(f"server not ready: {why}")
    if record.get("error"):
        raise SystemExit(f"{args.model}: {record['error']}")
    if not answered:
        why = f" ({record['kill_reason']})" if record["kill_reason"] else ""
        raise SystemExit(f"every case failed: the model did not answer{why}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
