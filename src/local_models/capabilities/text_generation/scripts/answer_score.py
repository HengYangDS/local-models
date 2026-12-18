"""Score the four smoke answers for each named target back to back in one host ticket.

Each target is `ollama:<catalog model>` or `llama:<catalog model>`. Targets run in the order
given, one after the other in one process: an Ollama target is asked through `/api/generate`
with the same body as `smoke.py` (thinking flag, `num_ctx` set to the same context, images for
the vision case) and unloaded (`keep_alive: 0`, waiting for `/api/ps` to drop it) before the
next target starts; a llama.cpp target starts `llama-server` at the same context through
`llama_smoke.serving` and asks through `/v1/chat/completions`. Every answer is saved in full and
scored by `answer_rubric.py`; rows are appended to `answer-score-<UTC>.rows.jsonl` and the
summary JSON is written beside it under `build/evidence/text-generation/`, with one server log
per llama.cpp target.

Usage: local-models eval text-generation answer-score <target> [<target> ...] [--ctx N]
       [--max-tokens N] [--port N]
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import argparse
import base64
import hashlib
import json
import time
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

import answer_rubric
import llama_smoke as harness

from local_models.core import catalog

OLLAMA = "http://127.0.0.1:11434"
CTX = 8192
MAX_TOKENS = 2048
TEMPERATURE = 0.7
TOP_P = 0.8
UNLOAD_TIMEOUT = 60


def parse_target(spec: str) -> tuple[str, str]:
    kind, sep, name = spec.partition(":")
    if not sep or kind not in ("ollama", "llama") or not name:
        raise SystemExit(f"{spec!r}: expected ollama:<model> or llama:<model>")
    return kind, name


def ollama_request(path: str, payload: dict | None = None):
    if payload is None:
        request = OLLAMA + path
    else:
        request = urllib.request.Request(
            OLLAMA + path,
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
    with urllib.request.urlopen(request, timeout=3600) as response:
        return json.load(response)


def ollama_resident(model_id: str) -> int | None:
    for entry in ollama_request("/api/ps").get("models") or []:
        if entry.get("name") == model_id or entry.get("model") == model_id:
            return entry.get("size")
    return None


def ask_ollama(
    model_id: str,
    prompt: str,
    image: str | None,
    think: bool,
    ctx: int,
    max_tokens: int,
):
    body = {
        "model": model_id,
        "prompt": prompt,
        "stream": False,
        "think": think,
        "keep_alive": "2m",
        "options": {
            "temperature": TEMPERATURE,
            "top_p": TOP_P,
            "num_predict": max_tokens,
            "num_ctx": ctx,
        },
    }
    if image:
        body["images"] = [image]
    start = time.perf_counter()
    data = ollama_request("/api/generate", body)
    return data, time.perf_counter() - start


def unload_ollama(model_id: str) -> bool:
    ollama_request("/api/generate", {"model": model_id, "keep_alive": 0})
    deadline = time.time() + UNLOAD_TIMEOUT
    while time.time() < deadline:
        if ollama_resident(model_id) is None:
            return True
        time.sleep(1)
    return False


def answer_row(
    spec: str,
    name: str,
    think: bool,
    wall: float,
    prompt_n,
    prompt_ps,
    gen_n,
    gen_ps,
    resident,
    answer: str,
    reasoning: str,
) -> dict:
    return {
        "target": spec,
        "name": name,
        "think": think,
        "wall_seconds": round(wall, 1),
        "prompt_tokens": prompt_n,
        "prompt_per_second": prompt_ps,
        "generated_tokens": gen_n,
        "generated_per_second": gen_ps,
        "resident_bytes": resident,
        "reasoning_chars": len(reasoning),
        "reasoning": reasoning,
        "answer": answer,
        "score": answer_rubric.tally(answer_rubric.SCORERS[name](answer)),
    }


def total_score(rows: list[dict]) -> dict:
    scored = [row["score"] for row in rows if "score" in row]
    return {
        "passed": sum(score["passed"] for score in scored),
        "total": sum(score["total"] for score in scored),
    }


def run_ollama(
    name: str,
    ctx: int,
    max_tokens: int,
    image: str | None,
    rows_path: Path,
) -> dict:
    model = catalog.load().models[name]
    spec = f"ollama:{name}"
    record = {
        "kind": "ollama",
        "name": name,
        "model_id": model.id,
        "revision": model.revision,
        "digest": None,
        "runtime_version": "",
        "context": ctx,
        "max_tokens": max_tokens,
        "resident_source": "ollama /api/ps size",
        "load_seconds": None,
        "cases": [],
        "score": None,
        "peak_rss_bytes": None,
        "unloaded": False,
    }
    try:
        record["runtime_version"] = ollama_request("/api/version").get("version", "")
        tags = ollama_request("/api/tags").get("models") or []
        record["digest"] = next((m.get("digest") for m in tags if m.get("name") == model.id), None)
    except Exception as error:
        harness.close_body(error)
        record["error"] = f"ollama not reachable: {error}"
        return finish(record)
    for case_name, prompt, think, needs_image in harness.CASES:
        if needs_image and image is None:
            row = {
                "target": spec,
                "name": case_name,
                "skipped": f"{harness.IMAGE} not found",
            }
            harness.append_row(rows_path, row)
            record["cases"].append(row)
            continue
        try:
            data, wall = ask_ollama(
                model.id, prompt, image if needs_image else None, think, ctx, max_tokens
            )
        except Exception as error:
            harness.close_body(error)
            row = {"target": spec, "name": case_name, "error": str(error)}
            harness.append_row(rows_path, row)
            record["cases"].append(row)
            print(f"{spec} {case_name}: ERROR {error}", flush=True)
            continue
        ev = data.get("eval_count")
        ed = (data.get("eval_duration") or 0) / 1e9
        pe = data.get("prompt_eval_count")
        pd = (data.get("prompt_eval_duration") or 0) / 1e9
        load = (data.get("load_duration") or 0) / 1e9
        if record["load_seconds"] is None:
            record["load_seconds"] = round(load, 1)
        row = answer_row(
            spec,
            case_name,
            think,
            wall,
            pe,
            round(pe / pd, 1) if pe and pd else None,
            ev,
            round(ev / ed, 1) if ev and ed else None,
            ollama_resident(model.id),
            data.get("response") or "",
            data.get("thinking") or "",
        )
        harness.append_row(rows_path, row)
        record["cases"].append(row)
        print(
            f"{spec} {case_name}: gen={ev}tok {harness.rate(row['generated_per_second'])}tok/s "
            f"wall={row['wall_seconds']}s score={row['score']['passed']}/{row['score']['total']}",
            flush=True,
        )
    record["unloaded"] = unload_ollama(model.id)
    return finish(record)


def run_llama(
    name: str,
    ctx: int,
    max_tokens: int,
    port: int,
    image: str | None,
    rows_path: Path,
    log_path: Path,
) -> dict:
    target = harness.resolve(name)
    model = target["model"]
    spec = f"llama:{name}"
    record = {
        "kind": "llama",
        "name": name,
        "model_id": model.id,
        "revision": model.revision,
        "licence": model.licence,
        "server_version": "",
        "command": [],
        "context": ctx,
        "max_tokens": max_tokens,
        "resident_source": "ps -o rss of llama-server",
        "load_seconds": None,
        "cases": [],
        "score": None,
        "peak_rss_bytes": None,
        "swap_peak_mib": None,
        "kill_reason": "",
        "exit": None,
    }
    with harness.serving(target, ctx, port, log_path) as run:
        record["server_version"] = run["server_version"]
        record["command"] = run["command"]
        record["load_seconds"] = run["load_seconds"]
        if run["load_seconds"] is None:
            why = run["state"]["kill_reason"] or f"exited {run['exit']}"
            record["error"] = f"server not ready: {why}"
        else:
            print(
                f"loaded {name} in {record['load_seconds']}s on {run['base']} ctx={ctx}",
                flush=True,
            )
            for case_name, prompt, think, needs_image in harness.CASES:
                if needs_image and (image is None or target["mmproj"] is None):
                    why = "no mmproj" if target["mmproj"] is None else f"{harness.IMAGE} not found"
                    row = {"target": spec, "name": case_name, "skipped": why}
                    harness.append_row(rows_path, row)
                    record["cases"].append(row)
                    continue
                try:
                    data, wall = harness.ask(
                        run["base"],
                        model.id,
                        prompt,
                        image if needs_image else None,
                        think,
                        max_tokens=max_tokens,
                        temperature=TEMPERATURE,
                        top_p=TOP_P,
                    )
                except Exception as error:
                    harness.close_body(error)
                    row = {"target": spec, "name": case_name, "error": str(error)}
                    harness.append_row(rows_path, row)
                    record["cases"].append(row)
                    print(f"{spec} {case_name}: ERROR {error}", flush=True)
                    if run["state"]["kill_reason"] or run["child"].poll() is not None:
                        break
                    continue
                timings = data.get("timings") or {}
                usage = data.get("usage") or {}
                message = ((data.get("choices") or [{}])[0]).get("message") or {}
                row = answer_row(
                    spec,
                    case_name,
                    think,
                    wall,
                    timings.get("prompt_n", usage.get("prompt_tokens")),
                    timings.get("prompt_per_second"),
                    timings.get("predicted_n", usage.get("completion_tokens")),
                    timings.get("predicted_per_second"),
                    harness.rss_bytes(run["child"].pid),
                    message.get("content") or "",
                    message.get("reasoning_content") or "",
                )
                harness.append_row(rows_path, row)
                record["cases"].append(row)
                print(
                    f"{spec} {case_name}: gen={row['generated_tokens']}tok "
                    f"{harness.rate(row['generated_per_second'])}tok/s "
                    f"wall={row['wall_seconds']}s "
                    f"score={row['score']['passed']}/{row['score']['total']}",
                    flush=True,
                )
        record["swap_peak_mib"] = round(run["state"]["swap_peak_mib"], 1)
        record["kill_reason"] = run["state"]["kill_reason"]
    record["exit"] = run["exit"]
    return finish(record)


def finish(record: dict) -> dict:
    rows = record["cases"]
    resident = [row["resident_bytes"] for row in rows if row.get("resident_bytes") is not None]
    record["peak_rss_bytes"] = max(resident) if resident else None
    record["score"] = total_score(rows)
    return record


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="answer-score",
        description="Score the four smoke answers for each target, back to back.",
    )
    parser.add_argument(
        "targets", nargs="+", help="ollama:<catalog model> or llama:<catalog model>"
    )
    parser.add_argument(
        "--ctx",
        type=int,
        default=CTX,
        help="context size in tokens, the same for every target",
    )
    parser.add_argument(
        "--max-tokens", type=int, default=MAX_TOKENS, help="generation cap per answer"
    )
    parser.add_argument(
        "--port", type=int, default=0, help="port for llama-server; default a free one"
    )
    args = parser.parse_args(argv)
    parsed = [parse_target(spec) for spec in args.targets]
    loaded = catalog.load()
    for kind, name in parsed:
        if name not in loaded.models:
            raise SystemExit(f"no model {name!r} in catalog/models.toml")
        runtime = loaded.models[name].runtime
        if kind == "ollama" and runtime != "ollama":
            raise SystemExit(f"{name}: runtime is {runtime!r}, not ollama")
        if kind == "llama":
            harness.resolve(name)

    harness.OUT.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    stem = f"answer-score-{stamp}"
    rows_path = harness.OUT / f"{stem}.rows.jsonl"
    report = harness.OUT / f"{stem}.json"
    rows_path.write_text("")
    image = None
    image_sha = None
    if harness.IMAGE.exists():
        raw = harness.IMAGE.read_bytes()
        image = base64.b64encode(raw).decode()
        image_sha = hashlib.sha256(raw).hexdigest()
    record = {
        "started": datetime.now(UTC).isoformat(timespec="seconds"),
        "context": args.ctx,
        "max_tokens": args.max_tokens,
        "temperature": TEMPERATURE,
        "top_p": TOP_P,
        "image_sha256": image_sha,
        "rubric_sha256": answer_rubric.source_sha256(),
        "targets": [],
    }
    for kind, name in parsed:
        if kind == "ollama":
            target = run_ollama(name, args.ctx, args.max_tokens, image, rows_path)
        else:
            log = harness.OUT / f"{stem}-{name}.log"
            target = run_llama(name, args.ctx, args.max_tokens, args.port, image, rows_path, log)
        record["targets"].append(target)
        score = target["score"]
        print(
            f"{kind}:{name}: score={score['passed']}/{score['total']}"
            + (f" error={target['error']}" if target.get("error") else ""),
            flush=True,
        )
    report.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    print(f"report={report}", flush=True)
    if not any(target["score"]["total"] for target in record["targets"]):
        raise SystemExit("every target failed: no case was scored")
    if any(target.get("error") for target in record["targets"]):
        raise SystemExit("a target failed: see the report")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
