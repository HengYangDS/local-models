"""Ask one llama.cpp GGUF package the smoke's math question at each level of its thinking switch.

Starts `llama-server` on a catalog `llama-cpp` package at 8192 tokens and sends the math question
of the `llama-smoke` cases once per level of the chat template's thinking switch. The switch is
the first of `SWITCHES` whose levels the server's `/apply-template` renders as distinct prompts,
so a name the template mentions without reading picks nothing. `reasoning_effort` (Qwen4) is
asked at `xhigh`, `high`, `low` and `off` with `chat_template_kwargs: {"enable_thinking": level
!= "off", "reasoning_effort": level}`: both are sent because llama-server's default `--reasoning
auto` passes `enable_thinking: true` itself, and the Qwen4 template refuses `true` with `off` and
`false` with any other level. `medium_effort` (Nemotron) is asked at `on`, `medium` (thinking
with the template's "reasoning effort: efficient" line) and `off`; `enable_thinking` alone at
`on` and `off`. A template with no such switch is refused, and so is a level the switch does not
have. The record keeps the prompt rendered at each level and why each earlier switch was passed
over. Each row records the reasoning and answer text, their lengths, token counts, rates, wall
time, resident size and the deterministic score of the final answer (`3^7 = 2187` and units
digit `1`). Rows, summary JSON and the server log are
written with the UTC start time under `build/evidence/text-generation/`; the watchdog stops the
server at the host's memory stop line.

Usage: local-models eval text-generation llama-reasoning <model> [--efforts LEVEL,...]
       [--ctx N] [--port N] [--max-tokens N]
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import argparse
import hashlib
import json
import time
from datetime import UTC, datetime

import answer_rubric
import llama_smoke as harness

# Each thinking switch a chat template may read, the richer first: its levels and the arguments
# of one level.
SWITCHES = {
    "reasoning_effort": (
        ("xhigh", "high", "low", "off"),
        lambda level: {"enable_thinking": level != "off", "reasoning_effort": level},
    ),
    "medium_effort": (
        ("on", "medium", "off"),
        lambda level: {"enable_thinking": level != "off", "medium_effort": level == "medium"},
    ),
    "enable_thinking": (("on", "off"), lambda level: {"enable_thinking": level == "on"}),
}
MAX_TOKENS = 2048
MATH_PROMPT = next(prompt for name, prompt, _think, _image in harness.CASES if name == "math")


def template_arguments(name: str, level: str) -> dict:
    """The chat-template arguments of one level of the named switch."""
    return SWITCHES[name][1](level)


def switch(base: str) -> tuple[str | None, dict, dict]:
    """The first switch whose levels the server renders as distinct prompts, with those prompts.

    Also returns why each switch before it was passed over; the name is None when none qualifies.
    A switch whose level the server refuses to render ends the search: the template reads it, so
    falling through to a poorer switch would measure less than the template offers.
    """
    passed = {}
    for name, (levels, _arguments) in SWITCHES.items():
        try:
            prompts = {
                level: harness.post(
                    base,
                    "/apply-template",
                    {
                        "messages": [{"role": "user", "content": MATH_PROMPT}],
                        "chat_template_kwargs": template_arguments(name, level),
                    },
                    60,
                )["prompt"]
                for level in levels
            }
        except Exception as error:  # the template refuses a level, or the server cannot render
            passed[name] = f"/apply-template: {harness.error_text(error)}"
            return None, {}, passed
        if len(set(prompts.values())) == len(prompts):
            return name, prompts, passed
        passed[name] = "two levels render the same prompt"
    return None, {}, passed


def efforts(text: str) -> list[str]:
    levels = [level.strip() for level in text.split(",") if level.strip()]
    if not levels:
        raise SystemExit("--efforts: no level given")
    return levels


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="llama-reasoning",
        description="Ask one llama.cpp GGUF package the math question at each reasoning effort.",
    )
    parser.add_argument("model", help="catalog model name whose runtime is llama-cpp")
    parser.add_argument(
        "--efforts",
        default=None,
        help="comma-separated levels of the template's switch (default all of them)",
    )
    parser.add_argument("--ctx", type=int, default=harness.CTX, help="context size in tokens")
    parser.add_argument("--port", type=int, default=0, help="port to serve on; default a free one")
    parser.add_argument("--max-tokens", type=int, default=MAX_TOKENS, help="generation cap")
    args = parser.parse_args(argv)
    requested = efforts(args.efforts) if args.efforts is not None else None
    known = {level for levels, _arguments in SWITCHES.values() for level in levels}
    unknown = [level for level in requested or [] if level not in known]
    if unknown:
        raise SystemExit(f"--efforts: {', '.join(unknown)} is a level of no thinking switch")

    target = harness.resolve(args.model)
    model = target["model"]
    harness.OUT.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    stem = f"llama-reasoning-{args.model}-{stamp}"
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
        "max_tokens": args.max_tokens,
        "prompt": MATH_PROMPT,
        "sources": harness.sources(__file__, harness.__file__, answer_rubric.__file__),
        "chat_template_sha256": None,
        "switch": None,
        "rendered": {},
        "passed_over": {},
        "started": datetime.now(UTC).isoformat(timespec="seconds"),
        "load_seconds": None,
        "cases": [],
        "peak_rss_bytes": None,
        "swap_peak_mib": None,
        "kill_reason": "",
        "exit": None,
    }
    answered = 0
    with harness.serving(target, args.ctx, args.port, log) as run:
        record["server_version"] = run["server_version"]
        record["command"] = run["command"]
        record["load_seconds"] = run["load_seconds"]
        if run["load_seconds"] is not None:
            template = harness.props(run["base"]).get("chat_template") or ""
            record["chat_template_sha256"] = hashlib.sha256(template.encode()).hexdigest()
            record["switch"], record["rendered"], record["passed_over"] = switch(run["base"])
            if record["switch"] is None:
                record["error"] = "no thinking switch: " + "; ".join(
                    f"{name}: {why}" for name, why in record["passed_over"].items()
                )
            else:
                accepted = SWITCHES[record["switch"]][0]
                levels = requested or list(accepted)
                unknown = [level for level in levels if level not in accepted]
                if unknown:
                    record["error"] = (
                        f"{', '.join(unknown)} not a level of {record['switch']} "
                        f"({', '.join(accepted)})"
                    )
        if run["load_seconds"] is not None and not record.get("error"):
            print(
                f"loaded {args.model} in {record['load_seconds']}s on {run['base']}",
                flush=True,
            )
            for effort in levels:
                try:
                    data, wall = harness.ask(
                        run["base"],
                        model.id,
                        MATH_PROMPT,
                        None,
                        True,
                        max_tokens=args.max_tokens,
                        template=template_arguments(record["switch"], effort),
                    )
                except Exception as error:
                    harness.append_row(rows_path, {"effort": effort, "error": str(error)})
                    harness.close_body(error)
                    print(f"{effort}: ERROR {error}", flush=True)
                    if run["state"]["kill_reason"] or run["child"].poll() is not None:
                        break
                    continue
                answered += 1
                reply = harness.parsed(data)
                score = answer_rubric.tally(answer_rubric.math(reply["answer"]))
                row = {
                    "effort": effort,
                    "wall_seconds": round(wall, 1),
                    "rss_bytes": harness.rss_bytes(run["child"].pid),
                    **reply,
                    "score": score,
                }
                harness.append_row(rows_path, row)
                print(
                    f"{effort}: gen={row['generated_tokens']}tok "
                    f"{harness.rate(row['generated_per_second'])}tok/s wall={row['wall_seconds']}s "
                    f"reasoning={row['reasoning_chars']}chars "
                    f"score={score['passed']}/{score['total']}",
                    flush=True,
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
    print(
        f"load={record['load_seconds']}s peak_rss={peak_text} "
        f"swap_peak={record['swap_peak_mib']}MiB kill_reason={record['kill_reason'] or 'none'} "
        f"exit={record['exit']} report={report}",
        flush=True,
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
