"""The Ollama probe scripts exit non-zero when every model call fails."""

import io
import runpy
import sys
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from local_models.core import paths


def fake_urlopen(fail_generate: bool):
    def urlopen(target, timeout=None):
        url = target.full_url if isinstance(target, urllib.request.Request) else target
        if url.endswith("/api/ps"):
            return io.BytesIO(b'{"models": []}')
        if fail_generate and isinstance(target, urllib.request.Request):
            raise urllib.error.HTTPError(url, 500, "failed", {}, None)
        raise urllib.error.URLError("refused")

    return urlopen


@pytest.mark.filterwarnings("ignore::ResourceWarning")
@pytest.mark.filterwarnings("ignore::pytest.PytestUnraisableExceptionWarning")
def test_smoke_exits_non_zero_when_every_case_fails(monkeypatch, capsys):
    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen(fail_generate=True))
    monkeypatch.setattr(sys, "argv", ["smoke.py", "http://fake"])
    script = Path(paths.scripts("text-generation")) / "smoke.py"
    with pytest.raises(SystemExit, match="every case failed"):
        runpy.run_path(str(script), run_name="__main__")


@pytest.mark.filterwarnings("ignore::ResourceWarning")
@pytest.mark.filterwarnings("ignore::pytest.PytestUnraisableExceptionWarning")
def test_longctx_probe_exits_non_zero_when_every_call_fails(monkeypatch, capsys):
    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen(fail_generate=True))
    monkeypatch.setattr(sys, "argv", ["longctx_probe.py", "512"])
    script = Path(paths.scripts("text-generation")) / "longctx_probe.py"
    with pytest.raises(SystemExit, match="every model call failed"):
        runpy.run_path(str(script), run_name="__main__")
