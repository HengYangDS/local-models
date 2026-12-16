import io
import json
import sys
import urllib.error

import pytest

from local_models.core import clients


class Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def opener(answer, seen=None):
    def open_(request, timeout):
        if seen is not None:
            seen.append((request.full_url, json.loads(request.data)))
        if isinstance(answer, Exception):
            raise answer
        return Response(json.dumps(answer).encode())

    return open_


def test_ollama_chat_sends_options_and_returns_content():
    seen = []
    text = clients.ollama_chat(
        "http://h",
        "m",
        [{"role": "user", "content": "hi"}],
        {"num_ctx": 4096},
        5,
        opener({"message": {"content": "ok"}}, seen),
        keep_alive="30m",
    )
    assert text == "ok"
    url, body = seen[0]
    assert url == "http://h/api/chat" and body["keep_alive"] == "30m" and body["stream"] is False


def test_ollama_chat_requires_num_ctx():
    with pytest.raises(ValueError, match="num_ctx"):
        clients.ollama_chat("http://h", "m", [], {}, 5, opener({}))


def test_unusable_answers_are_unavailable():
    with pytest.raises(clients.Unavailable):
        clients.ollama_chat("http://h", "m", [], {"num_ctx": 1}, 5, opener({"x": 1}))
    with pytest.raises(clients.Unavailable):
        clients.openai_chat("http://h", "m", [], 5, opener({"choices": []}))
    with pytest.raises(clients.Unavailable):
        clients.ollama_embed("http://h", "m", ["a", "b"], 5, opener({"embeddings": [[1.0]]}))
    with pytest.raises(clients.Unavailable, match="refused"):
        clients.post("http://h", {}, 5, opener(urllib.error.URLError("refused")))


def test_embed_and_openai_chat():
    assert clients.ollama_embed("http://h", "m", ["a"], 5, opener({"embeddings": [[0.5]]})) == [
        [0.5]
    ]
    answer = {"choices": [{"message": {"content": "text"}}]}
    assert clients.openai_chat("http://h", "m", [], 5, opener(answer)) == "text"


def test_adapter_round_trip(tmp_path, monkeypatch):
    script = tmp_path / "echo.py"
    script.write_text(
        "import json, sys\n"
        "for line in sys.stdin:\n"
        "    request = json.loads(line)\n"
        "    if request.get('fail'):\n"
        "        print(json.dumps({'error': 'bad'}), flush=True)\n"
        "    else:\n"
        "        print(json.dumps({'echo': request}), flush=True)\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(clients, "ADAPTERS", tmp_path)
    with clients.Adapter(sys.executable, "echo") as adapter:
        assert adapter.ask({"x": "文"}) == {"echo": {"x": "文"}}
        with pytest.raises(clients.Unavailable, match="bad"):
            adapter.ask({"fail": True})


def test_adapter_exit_and_absence(tmp_path, monkeypatch):
    (tmp_path / "quit.py").write_text("import sys\nsys.exit(3)\n", encoding="utf-8")
    monkeypatch.setattr(clients, "ADAPTERS", tmp_path)
    adapter = clients.Adapter(sys.executable, "quit")
    adapter.process.wait()
    with pytest.raises(clients.Unavailable, match="exited with 3"):
        adapter.ask({})
    adapter.close()
    with clients.Adapter(sys.executable, "quit") as late:
        with pytest.raises(clients.Unavailable, match="exited with 3"):
            for _ in range(3):
                late.ask({})
    with pytest.raises(clients.Unavailable, match="no adapter"):
        clients.Adapter(sys.executable, "absent")
