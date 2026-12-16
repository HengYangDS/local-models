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


def fake_catalog(monkeypatch):
    runtimes = {
        name: catalog.Runtime(name, "interpreter", f"/rt/{name}") for name in ("mlx-vlm", "glmocr")
    }
    model = catalog.Model("glm-ocr", "zai-org/GLM-OCR", "mlx-vlm", "hf", revision="abc")
    monkeypatch.setattr(
        catalog, "load", lambda: catalog.Catalog({}, {"glm-ocr": model}, runtimes, {}, {})
    )
    monkeypatch.setattr(pipeline, "WORK", pipeline.WORK.parent / "test-work")


def test_commands_name_the_pinned_snapshot_and_both_runtimes(monkeypatch, tmp_path):
    fake_catalog(monkeypatch)
    args = pipeline.parser().parse_args(["page.png", str(tmp_path), "--config", "k.yaml"])
    server, parse = pipeline.commands(catalog.load(), args)
    snap = str(pipeline.HUB / "models--zai-org--GLM-OCR" / "snapshots" / "abc")
    assert server[0] == "/rt/mlx-vlm" and snap in server and server[-1] == "1"
    assert parse[:5] == ["/rt/glmocr", "-I", "-m", "glmocr", "parse"]
    assert parse[6:8] == ["--config", "k.yaml"] and snap in parse


def test_a_ready_server_runs_the_parse_and_is_stopped(monkeypatch, tmp_path, capsys):
    fake_catalog(monkeypatch)
    server = Server()
    calls = iter([False, True])
    status = pipeline.main(
        ["page.png", str(tmp_path / "out")],
        popen=lambda command, stdout, stderr: server,
        run=lambda command, stdout, stderr: types.SimpleNamespace(returncode=0),
        ready=lambda port: next(calls),
        sleep=lambda seconds: None,
    )
    assert status == 0 and server.stopped
    assert "server ready after 1s" in capsys.readouterr().out


def test_a_server_that_exits_stops_the_run(monkeypatch, tmp_path, capsys):
    fake_catalog(monkeypatch)
    status = pipeline.main(
        ["page.png", str(tmp_path / "out"), "--tag", "t"],
        popen=lambda command, stdout, stderr: Server(exits=1),
        run=None,
        ready=lambda port: False,
        sleep=lambda seconds: None,
    )
    assert status == 3 and "did not become ready" in capsys.readouterr().out


def test_server_ready_reads_the_models_endpoint():
    class Answer:
        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

    def refused(url, timeout):
        raise OSError("refused")

    assert pipeline.server_ready(1, opener=lambda url, timeout: Answer())
    assert not pipeline.server_ready(1, opener=refused)
