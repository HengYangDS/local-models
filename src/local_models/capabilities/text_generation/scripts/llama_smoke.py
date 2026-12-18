"""Smoke-test one llama.cpp GGUF package from the catalog: load it, ask four questions, report.

Starts `llama-server` on the catalog model named on the command line (a model whose runtime is
the `llama-cpp` command), waits for `/health`, then asks the same four questions as the Ollama
smoke script through `/v1/chat/completions`: a short Chinese explanation, a multi-step
arithmetic problem, a small coding task and a description of a local screenshot. It prints load
time, prompt and generation tokens, throughput and the server's resident size after each case,
and writes the same numbers to JSON under `build/evidence/text-generation/`. A watchdog stops
the server's process group if swap in use reaches the host's 32 GiB stop line or the kernel's
memory-pressure level reaches 2.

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
import json
import socket
import subprocess
import threading
import time
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

from local_models.core import catalog, paths
from local_models.core.host import SWAP_STOP_MIB, pressure_level, stop_group, swap_used_mib

OUT = Path(paths.evidence("text-generation"))
CTX = 8192
LOAD_TIMEOUT = 1800
IMAGE = paths.LOOSE / "vision-test.png"

# The same four questions as smoke.py, so the two scripts' numbers compare.
CASES = [
    ("zh-short", "用一句话解释什么是混合专家模型（MoE）。", False),
    ("math", "3 的 7 次方是多少？请逐步计算，并说明 3 的 100 次方的个位数字。", False),
    (
        "code",
        "用 Python 写一个函数 chunk(lst, n)，把列表按每 n 个切块，处理后置空 n<=0 与空列表的情况。",
        False,
    ),
    (
        "vision",
        "描述这张图：标题是什么、有几根柱子、每根柱子的标签和数值分别是多少？",
        True,
    ),
]


def pick_files(package: Path, model_id: str) -> tuple[Path | None, Path | None]:
    """The main GGUF (the first shard of a split model) and the vision projector, if present."""
    ggufs = sorted(package.glob("*.gguf"))
    main = next((p for p in ggufs if p.name.startswith(model_id)), None)
    mmproj = next((p for p in ggufs if p.name.startswith("mmproj-")), None)
    return main, mmproj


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


def ready(base: str) -> bool:
    try:
        with urllib.request.urlopen(base + "/health", timeout=10) as response:
            return response.status == 200
    except OSError:  # URLError is an OSError
        return False


def ask(base: str, model_id: str, prompt: str, image: str | None):
    """One chat completion; returns the response JSON and the wall time in seconds."""
    content = prompt
    if image:
        content = [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": "data:image/png;base64," + image}},
        ]
    body = {
        "model": model_id,
        "messages": [{"role": "user", "content": content}],
        "max_tokens": 700,
        "temperature": 0.7,
        "top_p": 0.8,
        "stream": False,
    }
    request = urllib.request.Request(
        base + "/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    start = time.perf_counter()
    with urllib.request.urlopen(request, timeout=3600) as response:
        data = json.load(response)
    return data, time.perf_counter() - start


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
        if used is None:
            reason = "swap-unreadable"
        elif used >= SWAP_STOP_MIB:
            reason = "swap"
        elif level is not None and level >= 2:
            reason = "pressure"
        else:
            stop.wait(5)
            continue
        if child.poll() is not None:
            return
        if stop_group(child):
            state["kill_reason"] = reason
        return


def rate(value) -> str:
    return f"{value:.1f}" if isinstance(value, (int, float)) else "?"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="llama-smoke", description="Smoke-test one llama.cpp GGUF package from the catalog."
    )
    parser.add_argument("model", help="catalog model name whose runtime is llama-cpp")
    parser.add_argument("--port", type=int, default=0, help="port to serve on; default a free one")
    parser.add_argument("--ctx", type=int, default=CTX, help="context size in tokens")
    args = parser.parse_args(argv)

    loaded = catalog.load()
    if args.model not in loaded.models:
        raise SystemExit(f"no model {args.model!r} in catalog/models.toml")
    model = loaded.models[args.model]
    runtime = loaded.runtimes.get(model.runtime)
    if runtime is None or runtime.kind != "command":
        raise SystemExit(f"{args.model}: runtime {model.runtime!r} is not a command runtime")
    package = Path(paths.models("text")) / model.weights
    main_file, mmproj = pick_files(package, model.id)
    if main_file is None:
        raise SystemExit(f"{package}: no GGUF file starting with {model.id!r}")
    port = args.port or free_port()
    base = f"http://127.0.0.1:{port}"
    command = server_command(runtime.path(), main_file, mmproj, port, args.ctx)
    OUT.mkdir(parents=True, exist_ok=True)
    log = OUT / f"llama-smoke-{args.model}.log"
    report = OUT / f"llama-smoke-{args.model}.json"

    state = {"swap_peak_mib": swap_used_mib() or 0.0, "kill_reason": ""}
    record = {
        "model": args.model,
        "revision": model.revision,
        "licence": model.licence,
        "command": command,
        "context": args.ctx,
        "started": datetime.now(UTC).isoformat(timespec="seconds"),
        "load_seconds": None,
        "cases": [],
        "peak_rss_bytes": None,
        "swap_peak_mib": None,
        "kill_reason": "",
        "exit": None,
    }
    answered = 0
    stop = threading.Event()
    with log.open("w") as fh:
        child = subprocess.Popen(
            command, stdout=fh, stderr=subprocess.STDOUT, start_new_session=True
        )
        watcher = threading.Thread(target=watch, args=(child, stop, state), daemon=True)
        watcher.start()
        try:
            t0 = time.perf_counter()
            ok = False
            while True:
                if ready(base):
                    ok = True
                    break
                if child.poll() is not None or state["kill_reason"]:
                    break
                if time.perf_counter() - t0 > LOAD_TIMEOUT:
                    state["kill_reason"] = "load-timeout"
                    break
                time.sleep(1)
            if ok:
                record["load_seconds"] = round(time.perf_counter() - t0, 1)
                print(f"loaded {args.model} in {record['load_seconds']}s on {base}", flush=True)
                image = base64.b64encode(IMAGE.read_bytes()).decode() if IMAGE.exists() else None
                for name, prompt, needs_image in CASES:
                    if needs_image and (image is None or mmproj is None):
                        why = "no mmproj" if mmproj is None else f"{IMAGE} not found"
                        print(f"{name}: skipped, {why}", flush=True)
                        continue
                    try:
                        data, wall = ask(base, model.id, prompt, image if needs_image else None)
                    except Exception as error:
                        print(f"{name}: ERROR {error}", flush=True)
                        if state["kill_reason"] or child.poll() is not None:
                            break
                        continue
                    answered += 1
                    timings = data.get("timings") or {}
                    usage = data.get("usage") or {}
                    message = ((data.get("choices") or [{}])[0]).get("message") or {}
                    prompt_n = timings.get("prompt_n", usage.get("prompt_tokens"))
                    gen_n = timings.get("predicted_n", usage.get("completion_tokens"))
                    prompt_ps = timings.get("prompt_per_second")
                    gen_ps = timings.get("predicted_per_second")
                    rss = rss_bytes(child.pid)
                    if rss is not None:
                        record["peak_rss_bytes"] = max(record["peak_rss_bytes"] or 0, rss)
                    record["cases"].append(
                        {
                            "name": name,
                            "wall_seconds": round(wall, 1),
                            "prompt_tokens": prompt_n,
                            "generated_tokens": gen_n,
                            "prompt_per_second": prompt_ps,
                            "generated_per_second": gen_ps,
                            "rss_bytes": rss,
                        }
                    )
                    memory = f" rss={rss / 2**30:.1f}GiB" if rss is not None else ""
                    print(
                        f"{name}: prompt={prompt_n}tok {rate(prompt_ps)}tok/s gen={gen_n}tok "
                        f"{rate(gen_ps)}tok/s wall={wall:.1f}s{memory}",
                        flush=True,
                    )
                    text = (message.get("content") or "").replace("\n", " ")
                    print("   >>", text[:200], flush=True)
                    thinking = message.get("reasoning_content") or ""
                    if thinking:
                        print(f"   [thinking {len(thinking)} chars]", flush=True)
        finally:
            stop.set()
            stop_group(child)
            watcher.join()

    record["swap_peak_mib"] = round(state["swap_peak_mib"], 1)
    record["kill_reason"] = state["kill_reason"]
    record["exit"] = child.returncode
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
        raise SystemExit("every case failed: the model did not answer")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
