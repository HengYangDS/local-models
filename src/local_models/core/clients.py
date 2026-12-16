"""How capability code reaches a model: over HTTP, or through a process in the model's own runtime.

Capability code asks for an answer, an embedding or a batch of results and does not know which
runtime serves the model. Three transports cover every runtime on this host:

- `ollama`: Ollama's own API (chat and embed).
- `openai`: an OpenAI-compatible chat endpoint, such as `mlx_vlm.server`.
- `Adapter`: a script under `local_models/adapters/` run in the runtime's interpreter, kept alive
  for the run, exchanging one JSON object per line.
"""

import json
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

ADAPTERS = Path(__file__).resolve().parents[1] / "adapters"


class Unavailable(RuntimeError):
    """The model could not be reached or did not answer usably."""


def post(url: str, body: dict, timeout: float, opener=urllib.request.urlopen) -> dict:
    """POST JSON and return the decoded JSON answer, raising Unavailable on any failure."""
    request = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}
    )
    try:
        with opener(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as error:
        raise Unavailable(f"{url}: {error}") from error


def ollama_chat(
    base: str,
    model: str,
    messages: list[dict],
    options: dict,
    timeout: float,
    opener=urllib.request.urlopen,
    **extra,
) -> str:
    """One non-streamed chat answer from Ollama. `options` must set num_ctx (repository rule)."""
    if "num_ctx" not in options:
        raise ValueError("options must set num_ctx")
    body = {"model": model, "messages": messages, "options": options, "stream": False, **extra}
    answer = post(f"{base}/api/chat", body, timeout, opener)
    try:
        return answer["message"]["content"]
    except (KeyError, TypeError) as error:
        raise Unavailable(f"unexpected answer: {answer!r:.200}") from error


def ollama_embed(
    base: str, model: str, texts: list[str], timeout: float, opener=urllib.request.urlopen
) -> list[list[float]]:
    """Embeddings for a batch of texts from Ollama."""
    answer = post(f"{base}/api/embed", {"model": model, "input": texts}, timeout, opener)
    vectors = answer.get("embeddings") if isinstance(answer, dict) else None
    if not isinstance(vectors, list) or len(vectors) != len(texts):
        raise Unavailable(f"expected {len(texts)} embeddings")
    return vectors


def openai_chat(
    base: str,
    model: str,
    messages: list[dict],
    timeout: float,
    opener=urllib.request.urlopen,
    **extra,
) -> str:
    """One chat answer from an OpenAI-compatible endpoint."""
    body = {"model": model, "messages": messages, **extra}
    answer = post(f"{base}/v1/chat/completions", body, timeout, opener)
    try:
        return answer["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as error:
        raise Unavailable(f"unexpected answer: {answer!r:.200}") from error


class Adapter:
    """A runtime's adapter script, started once and fed one JSON request per line.

    The adapter loads its model on the first request and answers every request with one JSON line.
    An answer carrying "error" raises Unavailable.
    """

    def __init__(self, interpreter: str, name: str, popen=subprocess.Popen):
        script = ADAPTERS / f"{name}.py"
        if not script.is_file():
            raise Unavailable(f"no adapter {name!r}")
        self.process = popen(
            [interpreter, "-I", str(script)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )

    def ask(self, request: dict) -> dict:
        try:
            self.process.stdin.write(json.dumps(request, ensure_ascii=False) + "\n")
            self.process.stdin.flush()
        except BrokenPipeError as error:
            raise Unavailable(f"adapter exited with {self.process.wait()}") from error
        line = self.process.stdout.readline()
        if not line:
            raise Unavailable(f"adapter exited with {self.process.wait()}")
        answer = json.loads(line)
        if "error" in answer:
            raise Unavailable(answer["error"])
        return answer

    def close(self) -> None:
        try:
            self.process.stdin.close()
        except BrokenPipeError:
            pass
        self.process.wait()
        self.process.stdout.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
