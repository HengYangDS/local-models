import io
import json
import types

from local_models.capabilities.document_ocr import pipeline
from local_models.core import catalog


class Server:
    def __init__(self, exits=None):
        self.exits, self.stopped = exits, False

    def poll(self):
        return self.exits

    def terminate(self):
        self.stopped = True

    def wait(self):
        return 0


def logged(capsys):
    """The stderr log records as text lines: the screen carries logs now, stdout stays empty."""
    out, err = capsys.readouterr()
    assert out == ""
    return "\n".join(json.loads(line).get("message", "") for line in err.splitlines())


def fake_catalog(monkeypatch):
    runtimes = {
        name: catalog.Runtime(name, "interpreter", f"/rt/{name}") for name in ("mlx-vlm", "glmocr")
    }
    model = catalog.Model("glm-ocr", "zai-org/GLM-OCR", "mlx-vlm", "hf", revision="abc")
    monkeypatch.setattr(
        catalog, "load", lambda: catalog.Catalog({}, {"glm-ocr": model}, runtimes, {}, {})
    )
    monkeypatch.setattr(pipeline, "WORK", pipeline.WORK.parent / "test-work")


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


def test_commands_name_the_pinned_snapshot_and_both_runtimes(monkeypatch, tmp_path):
    fake_catalog(monkeypatch)
    monkeypatch.setenv("HF_HUB_CACHE", str(tmp_path / "hub"))
    args = pipeline.parser().parse_args(["page.png", str(tmp_path), "--config", "k.yaml"])
    server, parse = pipeline.commands(catalog.load(), args)
    snap = str(tmp_path / "hub" / "models--zai-org--GLM-OCR" / "snapshots" / "abc")
    assert server[0] == "/rt/mlx-vlm" and snap in server and server[-1] == "1"
    assert parse[:5] == ["/rt/glmocr", "-I", "-m", "glmocr", "parse"]
    assert parse[6:8] == ["--config", "k.yaml"] and snap in parse


def test_a_ready_server_runs_the_parse_and_is_stopped(monkeypatch, tmp_path, capsys):
    fake_catalog(monkeypatch)
    server, clock = Server(), Clock()
    calls = iter([False, True])
    status = pipeline.main(
        ["page.png", str(tmp_path / "out")],
        popen=lambda command, stdout, stderr: server,
        run=lambda command, stdout, stderr: types.SimpleNamespace(returncode=0),
        ready=lambda port, model: next(calls),
        sleep=clock.sleep,
        clock=clock,
    )
    assert status == 0 and server.stopped
    assert "server ready after 1s" in logged(capsys)


def test_a_server_that_exits_stops_the_run(monkeypatch, tmp_path, capsys):
    fake_catalog(monkeypatch)
    clock = Clock()
    status = pipeline.main(
        ["page.png", str(tmp_path / "out"), "--tag", "t"],
        popen=lambda command, stdout, stderr: Server(exits=1),
        run=None,
        ready=lambda port, model: False,
        sleep=clock.sleep,
        clock=clock,
    )
    assert status == 3 and "did not become ready" in logged(capsys)


def test_a_dead_server_is_refused_even_when_the_port_answers(monkeypatch, tmp_path, capsys):
    fake_catalog(monkeypatch)
    clock = Clock()
    ran = False

    def parse(command, stdout, stderr):
        nonlocal ran
        ran = True

    status = pipeline.main(
        ["page.png", str(tmp_path / "out"), "--tag", "t"],
        popen=lambda command, stdout, stderr: Server(exits=1),
        run=parse,
        ready=lambda port, model: True,
        sleep=clock.sleep,
        clock=clock,
    )
    out = logged(capsys)
    assert status == 3 and ran is False and "exited with status 1" in out


def test_a_server_that_never_answers_stops_at_the_deadline(monkeypatch, tmp_path, capsys):
    fake_catalog(monkeypatch)
    clock = Clock()
    status = pipeline.main(
        ["page.png", str(tmp_path / "out"), "--tag", "t"],
        popen=lambda command, stdout, stderr: Server(),
        run=None,
        ready=lambda port, model: False,
        sleep=clock.sleep,
        clock=clock,
    )
    assert status == 3 and clock.now == pipeline.READY_SECONDS
    assert f"did not become ready in {pipeline.READY_SECONDS}s" in logged(capsys)


def answer(payload):
    body = json.dumps(payload).encode() if not isinstance(payload, bytes) else payload

    class Answer:
        def __enter__(self):
            return io.BytesIO(body)

        def __exit__(self, *_):
            return False

    return lambda url, timeout: Answer()


def test_server_ready_needs_the_launched_model_in_the_models_endpoint():
    def refused(url, timeout):
        raise OSError("refused")

    snap = "/hub/models--zai-org--GLM-OCR/snapshots/abc"
    assert pipeline.server_ready(1, snap, opener=answer({"data": [{"id": snap}]}))
    other = answer({"data": [{"id": "/other/snapshot"}]})
    assert pipeline.server_ready(1, snap, opener=other) is False
    assert pipeline.server_ready(1, snap, opener=answer(b"not json")) is False
    assert pipeline.server_ready(1, snap, opener=refused) is False
