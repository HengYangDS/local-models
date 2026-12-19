"""Smoke-test one llama.cpp GGUF package from the catalog: load it, ask four questions, report.

Starts `llama-server` on the catalog model named on the command line (a model whose runtime is
the `llama-cpp` command), waits until `/health` is ready and `/props` names that package, then
asks the same four questions and thinking flags as the Ollama smoke script through
`/v1/chat/completions`: a short Chinese explanation, a multi-step arithmetic problem, a small
coding task and a description of a local screenshot. It prints load time, prompt and generation
tokens, throughput and the server's resident size after each case, appends one JSONL row per
case (answered, skipped or errored) under `build/evidence/text-generation/`, and writes the
summary JSON beside it, both named with the UTC start time. A watchdog stops the server's
process group if swap in use reaches the host's 32 GiB stop line or the kernel's memory-pressure
level reaches 2.

`resolve` and `serving` are the one server lifecycle the other llama.cpp evaluations import.

Surveyed 2026-12-18 (tool-survey "llama.cpp llama-server GGUF 文本模型冒烟测量脚本"): no
installed skill or CLI covers it; `llama-server` serves the API but prints no per-case token
counts or resident readings.

Usage: local-models eval text-generation llama-smoke <model> [--port N] [--ctx N]
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import argparse
import base64
import contextlib
import hashlib
import json
import signal
import socket
import subprocess
import threading
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

from local_models.core import catalog, paths
from local_models.core.host import (
    available_mib,
    memory_stop_reason,
    pressure_level,
    stop_group,
    swap_used_mib,
)

OUT = Path(paths.evidence("text-generation"))
CTX = 8192
LOAD_TIMEOUT = 1800
# shortcut: one margin for the key-value cache, compute buffers and the kernel's free reserve; it
# covers the windows measured here (Nemotron's cache is about 1.3 GiB at 163,840 tokens), and a
# model whose cache at its window is larger needs its cache counted instead.
LOAD_MARGIN_MIB = 8 * 1024
IMAGE = paths.LOOSE / "vision-test.png"

# name, prompt, think, needs_image: the same four questions and thinking flags as smoke.py, so
# the two scripts' numbers come from the same requests.
CASES = [
    ("zh-short", "用一句话解释什么是混合专家模型（MoE）。", False, False),
    (
        "math",
        "3 的 7 次方是多少？请逐步计算，并说明 3 的 100 次方的个位数字。",
        True,
        False,
    ),
    (
        "code",
        "用 Python 写一个函数 chunk(lst, n)，把列表按每 n 个切块，处理后置空 n<=0 与空列表的情况。",
        False,
        False,
    ),
    (
        "vision",
        "描述这张图：标题是什么、有几根柱子、每根柱子的标签和数值分别是多少？",
        False,
        True,
    ),
]


def pick_files(package: Path, model_id: str) -> tuple[Path | None, Path | None]:
    """The main GGUF (the first shard of a split model) and the vision projector, if present."""
    ggufs = sorted(package.glob("*.gguf"))
    main = next((p for p in ggufs if p.name.startswith(model_id)), None)
    mmproj = next((p for p in ggufs if p.name.startswith("mmproj-")), None)
    return main, mmproj


def headroom_reason(target: dict) -> str:
    """Why the files the server loads would not fit in memory now; "" when they fit.

    They are the main GGUF's shards (the files named for the model id) and the projector, not
    every GGUF in the package directory. The pressure watchdog samples every five seconds, and a
    load of tens of gigabytes can page other processes out between two samples, so a load that
    does not fit is not started.
    """
    model_id = target["model"].id
    files = [gguf for gguf in target["package"].glob("*.gguf") if gguf.name.startswith(model_id)]
    files += [target["mmproj"]] if target["mmproj"] is not None else []
    needed = sum(gguf.stat().st_size for gguf in files) / 2**20 + LOAD_MARGIN_MIB
    free = available_mib()
    if free is None:
        return "memory-unreadable"
    if free < needed:
        return f"headroom: needs {needed:,.0f} MiB, {free:,.0f} MiB available"
    return ""


def server_command(binary, main: Path, mmproj: Path | None, port: int, ctx: int) -> list[str]:
    command = [
        str(binary),
        "-m",
        str(main),
        "-c",
        str(ctx),
        "-ngl",
        "99",
        "--jinja",
        "--no-webui",
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
    ]
    if mmproj is not None:
        command += ["--mmproj", str(mmproj)]
    return command


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def close_body(error: BaseException) -> None:
    """An HTTPError keeps its response body open until closed; close it before dropping it."""
    if isinstance(error, urllib.error.HTTPError):
        error.close()


def error_text(error: BaseException) -> str:
    """The error, with an HTTP error's response body (the server's own message); closes it."""
    text = str(error)
    if isinstance(error, urllib.error.HTTPError):
        try:
            body = error.read().decode(errors="replace").strip()
        except Exception:  # the body cannot be read; the status line is still the error
            body = ""
        if body:
            text += f": {body}"
    close_body(error)
    return text


def ready(base: str) -> bool:
    try:
        with urllib.request.urlopen(base + "/health", timeout=10) as response:
            return response.status == 200
    except Exception as error:  # not answering yet, or not a llama-server
        close_body(error)
        return False


def props(base: str) -> dict:
    """The server's /props object; {} when it cannot be read as one."""
    try:
        with urllib.request.urlopen(base + "/props", timeout=10) as response:
            data = json.load(response)
    except Exception as error:  # not a llama-server /props
        close_body(error)
        return {}
    return data if isinstance(data, dict) else {}


def serves_model(base: str, main_file: Path) -> bool:
    """True when /props names our GGUF; a different server on the same port is never measured."""
    path = props(base).get("model_path")
    return isinstance(path, str) and bool(path) and Path(path).resolve() == main_file.resolve()


def parsed(data: dict) -> dict:
    """The fields a row records from one chat completion."""
    timings = data.get("timings") or {}
    usage = data.get("usage") or {}
    choice = (data.get("choices") or [{}])[0]
    message = choice.get("message") or {}
    reasoning = message.get("reasoning_content") or ""
    return {
        "prompt_tokens": timings.get("prompt_n", usage.get("prompt_tokens")),
        "cached_tokens": timings.get("cache_n"),
        "prompt_per_second": timings.get("prompt_per_second"),
        "generated_tokens": timings.get("predicted_n", usage.get("completion_tokens")),
        "generated_per_second": timings.get("predicted_per_second"),
        "finish_reason": choice.get("finish_reason"),
        "reasoning_chars": len(reasoning),
        "reasoning": reasoning,
        "answer": message.get("content") or "",
    }


def sources(*files: str | None) -> dict[str, str]:
    """sha256 of each script, by file name, so a record binds the code that produced it."""
    return {
        Path(name or "").name: hashlib.sha256(Path(name or "").read_bytes()).hexdigest()
        for name in files
    }


def ask(
    base: str,
    model_id: str,
    prompt: str,
    image: str | None,
    think: bool,
    *,
    max_tokens: int = 700,
    temperature: float = 0.7,
    top_p: float = 0.8,
    template: dict | None = None,
):
    """One chat completion; returns the response JSON and the wall time in seconds.

    `template` replaces the default `{"enable_thinking": think}` chat-template arguments.
    """
    content = prompt
    if image:
        content = [
            {"type": "text", "text": prompt},
            {
                "type": "image_url",
                "image_url": {"url": "data:image/png;base64," + image},
            },
        ]
    body = {
        "model": model_id,
        "messages": [{"role": "user", "content": content}],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "top_p": top_p,
        "stream": False,
        # Each prompt is prefilled whole; the server would otherwise reuse the previous prefix.
        "cache_prompt": False,
        "chat_template_kwargs": {"enable_thinking": think} if template is None else template,
    }
    start = time.perf_counter()
    data = post(base, "/v1/chat/completions", body, 3600)
    return data, time.perf_counter() - start


def post(base: str, path: str, body: dict, timeout: float) -> dict:
    """POST a JSON body to one of the server's endpoints; returns the response JSON object."""
    request = urllib.request.Request(
        base + path, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.load(response)
    if not isinstance(data, dict):
        raise ValueError("response is not a JSON object")
    return data


def rss_bytes(pid: int) -> int | None:
    """Resident size of one process now, from ps; None when ps prints nothing."""
    out = subprocess.run(
        ["ps", "-o", "rss=", "-p", str(pid)], capture_output=True, text=True
    ).stdout.strip()
    return int(out) * 1024 if out else None


def watch(child, stop: threading.Event, state: dict) -> None:
    """Stop the server's group when swap or memory pressure reaches the host's stop line."""
    while not stop.is_set() and child.poll() is None:
        used = swap_used_mib()
        level = pressure_level()
        if used is not None:
            state["swap_peak_mib"] = max(state["swap_peak_mib"], used)
        reason = memory_stop_reason(used, level)
        if not reason:
            stop.wait(5)
            continue
        if stop.is_set() or child.poll() is not None:
            return
        if stop_group(child):
            state["kill_reason"] = reason
        return


def rate(value) -> str:
    return f"{value:.1f}" if isinstance(value, (int, float)) else "?"


def append_row(path: Path, row: dict) -> None:
    with path.open("a") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def server_version(binary) -> str:
    """The first line of `llama-server --version`, or "" when it cannot be read."""
    try:
        done = subprocess.run(
            [str(binary), "--version"], capture_output=True, text=True, timeout=30
        )
    except subprocess.TimeoutExpired:
        return ""
    except OSError:
        return ""
    lines = (done.stdout or done.stderr).strip().splitlines()
    return lines[0] if lines else ""


def exit_on_signal(signum, _frame):
    """Turn SIGTERM and SIGHUP into SystemExit so the finally block stops the server group."""
    raise SystemExit(128 + signum)


@contextlib.contextmanager
def stop_signals():
    """Route SIGTERM and SIGHUP to SystemExit while the server runs, then restore them."""
    previous = {signum: signal.getsignal(signum) for signum in (signal.SIGTERM, signal.SIGHUP)}
    for signum in previous:
        signal.signal(signum, exit_on_signal)
    try:
        yield
    finally:
        for signum, handler in previous.items():
            signal.signal(signum, handler)


def resolve(name: str) -> dict:
    """The catalog model, runtime, package, main GGUF and projector of a llama-cpp model."""
    loaded = catalog.load()
    if name not in loaded.models:
        raise SystemExit(f"no model {name!r} in catalog/models.toml")
    model = loaded.models[name]
    runtime = loaded.runtimes.get(model.runtime)
    if runtime is None or runtime.kind != "command":
        raise SystemExit(f"{name}: runtime {model.runtime!r} is not a command runtime")
    if not model.weights:
        raise SystemExit(f"{name}: no weights package in catalog/models.toml")
    package = Path(paths.models("text")) / model.weights
    if not package.is_dir():
        raise SystemExit(f"{package}: no package directory")
    main_file, mmproj = pick_files(package, model.id)
    if main_file is None:
        raise SystemExit(f"{package}: no GGUF file starting with {model.id!r}")
    return {
        "model": model,
        "runtime": runtime,
        "package": package,
        "main_file": main_file,
        "mmproj": mmproj,
    }


@contextlib.contextmanager
def serving(target: dict, ctx: int, port: int = 0, log_path: Path | None = None):
    """Start llama-server on a resolved package; yield the run and stop its group on exit.

    The yielded dict holds model, base, port, command, server_version, child, load_seconds (None
    when the server never became ready), state (swap_peak_mib, kill_reason) and exit. A package
    that does not fit in the memory available now is not started: child stays None and
    kill_reason says why.
    """
    model = target["model"]
    main_file = target["main_file"]
    port = port or free_port()
    base = f"http://127.0.0.1:{port}"
    binary = target["runtime"].path()
    command = server_command(binary, main_file, target["mmproj"], port, ctx)
    state = {"swap_peak_mib": swap_used_mib() or 0.0, "kill_reason": ""}
    run = {
        "model": model,
        "base": base,
        "port": port,
        "command": command,
        "server_version": server_version(binary),
        "child": None,
        "load_seconds": None,
        "state": state,
        "exit": None,
    }
    state["kill_reason"] = headroom_reason(target)
    if state["kill_reason"]:
        yield run
        return
    stop = threading.Event()
    watcher = None
    with stop_signals():
        fh = log_path.open("w") if log_path is not None else open(os.devnull, "w")
        try:
            try:
                child = subprocess.Popen(
                    command, stdout=fh, stderr=subprocess.STDOUT, start_new_session=True
                )
            except OSError as error:
                raise SystemExit(f"{command[0]}: cannot start: {error}") from error
            run["child"] = child
            watcher = threading.Thread(target=watch, args=(child, stop, state), daemon=True)
            watcher.start()
            t0 = time.perf_counter()
            while True:
                if child.poll() is not None or state["kill_reason"]:
                    break
                if ready(base) and serves_model(base, main_file) and child.poll() is None:
                    run["load_seconds"] = round(time.perf_counter() - t0, 1)
                    break
                if time.perf_counter() - t0 > LOAD_TIMEOUT:
                    state["kill_reason"] = "load-timeout"
                    break
                time.sleep(1)
            yield run
        finally:
            stop.set()
            # The watcher may be stopping the group itself; let it finish before stopping it here.
            if watcher is not None:
                watcher.join()
            child = run["child"]
            if child is not None:
                run["exit"] = child.poll()
                stop_group(child)
            fh.close()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="llama-smoke",
        description="Smoke-test one llama.cpp GGUF package from the catalog.",
    )
    parser.add_argument("model", help="catalog model name whose runtime is llama-cpp")
    parser.add_argument("--port", type=int, default=0, help="port to serve on; default a free one")
    parser.add_argument("--ctx", type=int, default=CTX, help="context size in tokens")
    args = parser.parse_args(argv)

    target = resolve(args.model)
    model = target["model"]
    mmproj = target["mmproj"]
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    stem = f"llama-smoke-{args.model}-{stamp}"
    log = OUT / f"{stem}.log"
    rows_path = OUT / f"{stem}.rows.jsonl"
    report = OUT / f"{stem}.json"
    rows_path.write_text("")

    record = {
        "model": args.model,
        "revision": model.revision,
        "licence": model.licence,
        "server_version": "",
        "command": [],
        "context": args.ctx,
        "started": datetime.now(UTC).isoformat(timespec="seconds"),
        "load_seconds": None,
        "cases": [],
        "peak_rss_bytes": None,
        "swap_peak_mib": None,
        "kill_reason": "",
        "exit": None,
        "image_sha256": None,
        "sources": sources(__file__),
    }
    answered = 0
    with serving(target, args.ctx, args.port, log) as run:
        record["server_version"] = run["server_version"]
        record["command"] = run["command"]
        record["load_seconds"] = run["load_seconds"]
        if run["load_seconds"] is not None:
            print(
                f"loaded {args.model} in {record['load_seconds']}s on {run['base']}",
                flush=True,
            )
            image = None
            if IMAGE.exists():
                raw = IMAGE.read_bytes()
                image = base64.b64encode(raw).decode()
                record["image_sha256"] = hashlib.sha256(raw).hexdigest()
            for name, prompt, think, needs_image in CASES:
                if needs_image and (image is None or mmproj is None):
                    why = "no mmproj" if mmproj is None else f"{IMAGE} not found"
                    append_row(rows_path, {"name": name, "skipped": why})
                    print(f"{name}: skipped, {why}", flush=True)
                    continue
                try:
                    data, wall = ask(
                        run["base"],
                        model.id,
                        prompt,
                        image if needs_image else None,
                        think,
                    )
                except Exception as error:
                    append_row(rows_path, {"name": name, "error": str(error)})
                    close_body(error)
                    print(f"{name}: ERROR {error}", flush=True)
                    if run["state"]["kill_reason"] or run["child"].poll() is not None:
                        break
                    continue
                answered += 1
                reply = parsed(data)
                prompt_n, gen_n = reply["prompt_tokens"], reply["generated_tokens"]
                prompt_ps, gen_ps = reply["prompt_per_second"], reply["generated_per_second"]
                rss = rss_bytes(run["child"].pid)
                text = reply["answer"].replace("\n", " ")
                thinking = reply["reasoning"]
                append_row(
                    rows_path,
                    {
                        "name": name,
                        "think": think,
                        "wall_seconds": round(wall, 1),
                        "prompt_tokens": prompt_n,
                        "generated_tokens": gen_n,
                        "prompt_per_second": prompt_ps,
                        "generated_per_second": gen_ps,
                        "rss_bytes": rss,
                        "reasoning_chars": len(thinking),
                    },
                )
                memory = f" rss={rss / 2**30:.1f}GiB" if rss is not None else ""
                print(
                    f"{name}: prompt={prompt_n}tok {rate(prompt_ps)}tok/s gen={gen_n}tok "
                    f"{rate(gen_ps)}tok/s wall={wall:.1f}s{memory}",
                    flush=True,
                )
                print("   >>", text[:200], flush=True)
                if thinking:
                    print(f"   [thinking {len(thinking)} chars]", flush=True)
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
    if not answered:
        why = f" ({record['kill_reason']})" if record["kill_reason"] else ""
        raise SystemExit(f"every case failed: the model did not answer{why}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
