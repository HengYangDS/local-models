"""Fakes for the llama.cpp and Ollama evaluations: a llama-server stand-in, a catalog, Ollama."""

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from local_models.capabilities.text_generation.scripts import llama_longctx
from local_models.core import catalog

# The scripts import their siblings as top-level modules (they run under -I with their own
# directory on sys.path), so patches go on that module, not on the package path.
harness = llama_longctx.harness

FAKE_SERVER = """
import argparse, json, os, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

if "--version" in sys.argv:
    print("version: fake (build 1)")
    raise SystemExit(0)

parser = argparse.ArgumentParser()
parser.add_argument("-m")
parser.add_argument("--mmproj")
parser.add_argument("--host", default="127.0.0.1")
parser.add_argument("--port", type=int, required=True)
args, _ = parser.parse_known_args()
mode = os.environ.get("FAKE_MODE", "")
if os.environ.get("FAKE_PIDFILE"):
    with open(os.environ["FAKE_PIDFILE"], "w") as fh:
        fh.write(str(os.getpid()))

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass
    def reply(self, code, payload):
        data = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path == "/health":
            self.reply(200 if self.server.ready else 503, {"status": "ok"})
        elif self.path == "/props":
            self.reply(200, {"model_path": self.server.model_path,
                             "chat_template": os.environ.get("FAKE_TEMPLATE", "")})
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"{}")
        if self.path == "/apply-template":
            # The prompt shows the arguments the template is declared to read, and no others.
            reads = [name for name in os.environ.get("FAKE_READS", "").split(",") if name]
            kwargs = body.get("chat_template_kwargs", {})
            if mode == "refuse-xhigh" and kwargs.get("reasoning_effort") == "xhigh":
                self.reply(400, {"error": {"message": "xhigh is not a level"}})
                return
            seen = {name: kwargs[name] for name in reads if name in kwargs}
            prompt = body["messages"][-1]["content"] + json.dumps(seen, sort_keys=True)
            self.reply(200, {"prompt": prompt})
            return
        if self.path == "/tokenize":
            # Two characters a token, so a run's prompt sizes are known exactly.
            if mode == "no-tokenize":
                self.reply(404, {"error": "no tokenize"})
            else:
                self.reply(200, {"tokens": list(range(len(body.get("content", "")) // 2))})
            return
        if mode == "fail-posts":
            self.reply(500, {"error": "boom"})
            return
        self.reply(200, {
            "choices": [{"message": {"content": "fake answer"}, "finish_reason": "stop"}],
            "timings": {"prompt_n": 10, "predicted_n": 3,
                        "prompt_per_second": 100.0, "predicted_per_second": 20.0},
            "usage": {"prompt_tokens": 10, "completion_tokens": 3},
        })

server = ThreadingHTTPServer((args.host, args.port), Handler)
server.ready = False
server.model_path = args.m

def become_ready():
    if mode != "never-ready":
        time.sleep(0.3)
        server.ready = True

threading.Thread(target=become_ready, daemon=True).start()
server.serve_forever()
"""


def write_script(path: Path, text: str) -> Path:
    path.write_text(text)
    path.chmod(0o755)
    return path


@pytest.fixture
def fake_environment(tmp_path, monkeypatch):
    """Set up a fake llama-server wrapper, two catalog models and evidence in tmp_path."""

    def setup(mode=""):
        out = tmp_path / "evidence"
        server = write_script(tmp_path / "fake_server.py", FAKE_SERVER)
        wrapper = tmp_path / "llama-server"
        write_script(wrapper, f'#!/bin/sh\nexec "{sys.executable}" "{server}" "$@"\n')
        package = tmp_path / "models" / "pkg"
        package.mkdir(parents=True)
        (package / "M-Q4.gguf").write_bytes(b"not a real model")
        (package / "mmproj-M.gguf").write_bytes(b"not a real projector")
        models = {
            "m": catalog.Model("m", "M-Q4", "llama-cpp", "hf:x/y", "r1", "MIT", "pkg"),
            "o": catalog.Model("o", "O-Q4", "ollama", "ollama:O-Q4", "", "Apache-2.0"),
        }
        runtimes = {
            "llama-cpp": catalog.Runtime("llama-cpp", "command", str(wrapper)),
            "ollama": catalog.Runtime("ollama", "command", "ollama"),
        }
        loaded = catalog.Catalog({}, models, runtimes, {}, {})
        monkeypatch.setattr(catalog, "load", lambda: loaded)
        monkeypatch.setattr(harness.paths, "models", lambda name: str(tmp_path / "models"))
        monkeypatch.setattr(harness, "OUT", out)
        monkeypatch.setattr(harness, "IMAGE", tmp_path / "missing.png")
        monkeypatch.setattr(harness, "swap_used_mib", lambda: 100.0)
        monkeypatch.setattr(harness, "pressure_level", lambda: 1)
        monkeypatch.setattr(harness, "available_mib", lambda: 10.0 * 2**20)
        monkeypatch.setenv("FAKE_MODE", mode)
        monkeypatch.setenv("FAKE_TEMPLATE", "{%- set effort = reasoning_effort or 'high' -%}")
        # As Qwen4's template does, it reads both switches.
        monkeypatch.setenv("FAKE_READS", "reasoning_effort,enable_thinking")
        monkeypatch.setenv("FAKE_PIDFILE", str(tmp_path / "server.pid"))
        return out

    return setup


class FakeOllama:
    """An in-process stand-in for the Ollama HTTP API, with a resident flag for /api/ps."""

    def __init__(self, response: str = "专家 路由", sticky: bool = False, status: int = 200):
        self.seen: list[tuple[str, dict]] = []
        self.unloaded = False
        self.response = response
        self.sticky = sticky  # the model stays resident after keep_alive 0
        self.status = status  # the status /api/generate answers questions with
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def reply(self, payload, status=200):
                data = json.dumps(payload).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                if self.path == "/api/version":
                    self.reply({"version": "0.0-fake"})
                elif self.path == "/api/tags":
                    self.reply({"models": [{"name": "O-Q4", "digest": "sha256:abc"}]})
                elif self.path == "/api/ps":
                    entry = {"name": "O-Q4", "model": "O-Q4", "size": 1234}
                    self.reply({"models": [] if outer.unloaded else [entry]})

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                outer.seen.append((self.path, body))
                if body.get("keep_alive") == 0:
                    outer.unloaded = not outer.sticky
                    self.reply({"done": True})
                    return
                if outer.status != 200:
                    self.reply({"error": "model not found"}, outer.status)
                    return
                self.reply(
                    {
                        "done_reason": "stop",
                        "response": outer.response,
                        "thinking": "t",
                        "eval_count": 5,
                        "eval_duration": 500_000_000,
                        "prompt_eval_count": 10,
                        "prompt_eval_duration": 100_000_000,
                        "load_duration": 2_000_000_000,
                    }
                )

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def close(self):
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture
def fake_ollama():
    """The FakeOllama class; each test closes the servers it starts."""
    return FakeOllama


@pytest.fixture
def one_report():
    """The one summary JSON of a run whose files start with `prefix`."""

    def read(out: Path, prefix: str) -> dict:
        reports = list(out.glob(f"{prefix}-*.json"))
        assert len(reports) == 1
        return json.loads(reports[0].read_text())

    return read
