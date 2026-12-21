"""Run the GLM-OCR pipeline on one page or a directory of pages, against a local mlx-vlm server.

Two processes in two runtimes: `mlx_vlm.server` serves the GLM-OCR snapshot the catalog pins, and
`glmocr parse` runs layout detection on the CPU and sends each region to that server. The server
is pinned to one sequence by default, because continuous batching changes GLM-OCR's output on the
same page, so every reading is taken with `--seqs 1`. The knobs the earlier runs varied are the
layout threshold (0.25 against the 0.3 default), the worker count (1 against 4), and the page
config that keeps headers, footers and page numbers (`keep-margins.yaml`).

Surveyed 2026-12-14 and 2026-12-17 (tool-survey "GLM-OCR 本地服务批处理运行器", and the same in
English): no installed skill, library entry or CLI drives this two-process local pipeline. It
replaces the shell runner of 2026-12-14.

Usage: local-models eval document-ocr pipeline <page-or-dir> <out-dir> [--config FILE]
       [--threshold X] [--workers N] [--port N] [--seqs N] [--tag NAME]
"""

import argparse
import json
import subprocess
import time
import urllib.request
from pathlib import Path

from local_models.core import catalog, screen
from local_models.core.paths import WORK

READY_SECONDS = 180


def snapshot(c: catalog.Catalog) -> Path:
    """The Hugging Face snapshot of the GLM-OCR revision the catalog pins."""
    return c.models["glm-ocr"].snapshot()


def server_ready(port: int, model: str, opener=urllib.request.urlopen) -> bool:
    """True only when the server on `port` lists the snapshot this run launched."""
    try:
        with opener(f"http://127.0.0.1:{port}/v1/models", timeout=2) as answer:
            served = json.load(answer)
    except OSError, ValueError:
        return False
    wanted = Path(model).expanduser().resolve()
    entries = served.get("data", []) if isinstance(served, dict) else []
    return any(
        isinstance(entry, dict)
        and isinstance(entry.get("id"), str)
        and Path(entry["id"]).expanduser().resolve() == wanted
        for entry in entries
    )


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="pipeline", description=__doc__.splitlines()[0])
    p.add_argument("page", help="a page image or a directory of pages")
    p.add_argument("out", help="the output directory")
    p.add_argument("--config", help="a glmocr page config, such as keep-margins.yaml")
    p.add_argument("--threshold", default="0.3", help="layout threshold (default 0.3)")
    p.add_argument("--workers", default="4")
    p.add_argument("--port", type=int, default=8982)
    p.add_argument("--seqs", default="1", help="server sequences; keep 1 for repeatable output")
    p.add_argument("--tag", help="names the logs; default is the output directory's name")
    return p


def commands(c: catalog.Catalog, args) -> tuple[list[str], list[str]]:
    """The server and parse command lines."""
    snap = str(snapshot(c))
    server = [
        *c.runtimes["mlx-vlm"].python(),
        *("-I", "-m", "mlx_vlm.server", "--model", snap),
        *("--port", str(args.port), "--max-num-seqs", args.seqs),
    ]
    parse = [*c.runtimes["glmocr"].python(), "-I", "-m", "glmocr", "parse", args.page]
    if args.config:
        parse += ["--config", args.config]
    parse += [
        *("--mode", "selfhosted", "--layout-device", "cpu", "--no-layout-vis", "-o", args.out),
        *("--set", "pipeline.ocr_api.api_url", f"http://127.0.0.1:{args.port}/v1/chat/completions"),
        *("--set", "pipeline.ocr_api.model", snap),
        *("--set", "pipeline.layout.model_dir", "PaddlePaddle/PP-DocLayoutV3_safetensors"),
        *("--set", "pipeline.layout.threshold", args.threshold),
        *("--set", "pipeline.max_workers", args.workers),
    ]
    return server, parse


def main(
    argv=None,
    popen=subprocess.Popen,
    run=subprocess.run,
    ready=server_ready,
    sleep=time.sleep,
    clock=time.monotonic,
):
    args = parser().parse_args(argv)
    c = catalog.load()
    server_command, parse_command = commands(c, args)
    snap = str(snapshot(c))
    work = WORK / "glmocr"
    work.mkdir(parents=True, exist_ok=True)
    Path(args.out).mkdir(parents=True, exist_ok=True)
    tag = args.tag or Path(args.out).name
    server_log, parse_log = work / f"server-{tag}.log", work / f"parse-{tag}.log"
    with server_log.open("w") as log:
        server = popen(server_command, stdout=log, stderr=subprocess.STDOUT)
    try:
        start = clock()
        while True:
            if server.poll() is not None:
                tail = server_log.read_text(errors="replace").splitlines()[-20:]
                screen.error(
                    "\n".join(
                        str(x)
                        for x in [
                            f"server did not become ready: it exited with status {server.poll()}",
                            *tail,
                        ]
                    )
                )
                return 3
            if ready(args.port, snap):
                break
            if clock() - start >= READY_SECONDS:
                tail = server_log.read_text(errors="replace").splitlines()[-20:]
                screen.error(
                    "\n".join(
                        str(x)
                        for x in [
                            f"server did not become ready in {round(clock() - start)}s",
                            *tail,
                        ]
                    )
                )
                return 3
            sleep(1)
        screen.info(f"server ready after {round(clock() - start)}s")
        with parse_log.open("w") as log:
            status = run(parse_command, stdout=log, stderr=subprocess.STDOUT).returncode
        screen.info(f"parse status={status}, log={parse_log}, output={args.out}")
        return status
    finally:
        server.terminate()
        server.wait()
