"""llama_smoke: package files, server command, the chat request, a whole run and the watchdog."""

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from local_models import cli
from local_models.capabilities.text_generation.scripts import llama_smoke
from local_models.core import catalog, host

FAKE_SERVER = """
import argparse, json, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

parser = argparse.ArgumentParser()
parser.add_argument("-m")
parser.add_argument("--mmproj")
parser.add_argument("--host", default="127.0.0.1")
parser.add_argument("--port", type=int, required=True)
args, _ = parser.parse_known_args()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass
    def do_GET(self):
        if self.path == "/health":
            code = 200 if self.server.ready else 503
            data = b'{"status": "ok"}' if self.server.ready else b'{"error": "loading"}'
            self.send_response(code)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        data = json.dumps({
            "choices": [{"message": {"content": "fake answer"}}],
            "timings": {"prompt_n": 10, "predicted_n": 3,
                        "prompt_per_second": 100.0, "predicted_per_second": 20.0},
            "usage": {"prompt_tokens": 10, "completion_tokens": 3},
        }).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

server = ThreadingHTTPServer((args.host, args.port), Handler)
server.ready = False

def become_ready():
    time.sleep(0.3)
    server.ready = True

threading.Thread(target=become_ready, daemon=True).start()
server.serve_forever()
"""


def write_script(path: Path, text: str) -> Path:
    path.write_text(text)
    path.chmod(0o755)
    return path


def fake_environment(tmp_path, monkeypatch, ready=True):
    """A fake llama-server wrapper, package files, catalog and evidence path in tmp_path."""
    server = write_script(tmp_path / "fake_server.py", FAKE_SERVER if ready else "")
    wrapper = write_script(
        tmp_path / "llama-server",
        f'#!/bin/sh\nexec "{sys.executable}" "{server}" "$@"\n',
    )
    package = tmp_path / "models" / "pkg"
    package.mkdir(parents=True)
    (package / "M-Q4.gguf").write_bytes(b"not a real model")
    (package / "mmproj-M.gguf").write_bytes(b"not a real projector")
    model = catalog.Model("m", "M-Q4", "llama-cpp", "hf:x/y", "r1", "MIT", "pkg")
    runtime = catalog.Runtime("llama-cpp", "command", str(wrapper))
    monkeypatch.setattr(
        llama_smoke.catalog,
        "load",
        lambda: catalog.Catalog({}, {"m": model}, {"llama-cpp": runtime}, {}, {}),
    )
    monkeypatch.setattr(llama_smoke.paths, "models", lambda name: str(tmp_path / "models"))
    out = tmp_path / "evidence"
    monkeypatch.setattr(llama_smoke, "OUT", out)
    monkeypatch.setattr(llama_smoke, "IMAGE", tmp_path / "missing.png")
    # The test must not depend on this host's memory readings.
    monkeypatch.setattr(llama_smoke, "swap_used_mib", lambda: 100.0)
    monkeypatch.setattr(llama_smoke, "pressure_level", lambda: 1)
    return out / "llama-smoke-m.json"


def test_pick_files_takes_the_first_shard_and_the_projector(tmp_path):
    for name in (
        "M-00002-of-00003.gguf",
        "M-00001-of-00003.gguf",
        "M-00003-of-00003.gguf",
        "mmproj-M-BF16.gguf",
        "README.md",
    ):
        (tmp_path / name).write_bytes(b"")
    main, mmproj = llama_smoke.pick_files(tmp_path, "M")
    assert main.name == "M-00001-of-00003.gguf"
    assert mmproj.name == "mmproj-M-BF16.gguf"


def test_pick_files_reports_missing_files_as_none(tmp_path):
    assert llama_smoke.pick_files(tmp_path, "M") == (None, None)


def test_server_command_sets_context_layers_port_and_projector():
    command = llama_smoke.server_command(
        "/b/llama-server", Path("/w/m.gguf"), Path("/w/mm.gguf"), 8081, 8192
    )
    assert command[0] == "/b/llama-server"
    assert command[command.index("-m") + 1] == "/w/m.gguf"
    assert command[command.index("-c") + 1] == "8192"
    assert command[command.index("-ngl") + 1] == "99"
    assert command[command.index("--port") + 1] == "8081"
    assert command[-2:] == ["--mmproj", "/w/mm.gguf"]
    plain = llama_smoke.server_command("/b/llama-server", Path("/w/m.gguf"), None, 8081, 8192)
    assert "--mmproj" not in plain


def test_ask_posts_a_chat_completion_and_sends_the_image_as_a_data_url():
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append((self.path, body))
            data = json.dumps({"choices": [{"message": {"content": "ok"}}]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{server.server_address[1]}"
        data, wall = llama_smoke.ask(base, "M-Q4", "hello", None)
        assert data["choices"][0]["message"]["content"] == "ok"
        assert wall >= 0
        _, body = seen[0]
        assert seen[0][0] == "/v1/chat/completions"
        assert body["model"] == "M-Q4" and body["messages"][0]["content"] == "hello"
        llama_smoke.ask(base, "M-Q4", "look", "QUJD")
        content = seen[1][1]["messages"][0]["content"]
        assert content[0] == {"type": "text", "text": "look"}
        assert content[1]["image_url"]["url"] == "data:image/png;base64,QUJD"
    finally:
        server.shutdown()
        server.server_close()


def test_llama_smoke_is_declared_heavy():
    assert cli.evaluations_of("text-generation")["llama-smoke"].heavy


def test_a_run_writes_load_time_cases_and_memory_then_stops_the_server(tmp_path, monkeypatch):
    report = fake_environment(tmp_path, monkeypatch)
    assert llama_smoke.main(["m"]) == 0
    record = json.loads(report.read_text())
    assert record["model"] == "m" and record["revision"] == "r1" and record["licence"] == "MIT"
    assert record["command"][0].endswith("llama-server")
    assert record["command"][-2:] == ["--mmproj", str(tmp_path / "models/pkg/mmproj-M.gguf")]
    assert record["load_seconds"] is not None
    assert [case["name"] for case in record["cases"]] == ["zh-short", "math", "code"]
    assert record["cases"][0]["generated_tokens"] == 3
    assert record["cases"][0]["generated_per_second"] == 20.0
    assert record["peak_rss_bytes"] > 0
    assert record["kill_reason"] == "" and record["exit"] != 0


def test_the_watchdog_stops_the_server_when_swap_is_over_the_limit(tmp_path, monkeypatch):
    report = fake_environment(tmp_path, monkeypatch)
    monkeypatch.setattr(llama_smoke, "swap_used_mib", lambda: host.SWAP_STOP_MIB + 1)
    with pytest.raises(SystemExit, match="server not ready: swap"):
        llama_smoke.main(["m"])
    record = json.loads(report.read_text())
    assert record["kill_reason"] == "swap" and record["cases"] == []
