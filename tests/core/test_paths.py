from local_models.core import paths


def test_paths_derive_from_the_repository():
    assert (paths.REPO / "pyproject.toml").is_file()
    assert paths.evidence("x") == paths.REPO / "build" / "evidence" / "x"


def test_tool_cache_follows_its_override(monkeypatch, tmp_path):
    monkeypatch.setenv("ETHOS_TOOL_CACHE", str(tmp_path))
    assert paths.tool_cache("voice") == tmp_path / "voice"
    monkeypatch.delenv("ETHOS_TOOL_CACHE")
    assert paths.tool_cache("voice").name == "voice"
