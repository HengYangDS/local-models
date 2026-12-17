import pytest

from local_models.core import paths


def test_paths_derive_from_the_repository():
    assert (paths.REPO / "pyproject.toml").is_file()
    assert paths.evidence("x") == str(paths.REPO / "build" / "evidence" / "x")
    assert paths.models("video") == str(paths.REPO / "build" / "runtime" / "models" / "video")
    assert paths.scripts("speech-recognition").endswith("capabilities/speech_recognition/scripts")


def test_tool_cache_follows_its_override(monkeypatch, tmp_path):
    monkeypatch.setenv("ETHOS_TOOL_CACHE", str(tmp_path))
    assert paths.tool_cache("voice") == str(tmp_path / "voice")
    monkeypatch.delenv("ETHOS_TOOL_CACHE")
    assert paths.tool_cache("voice").endswith("tool-cache/voice")


def test_derived_changes_the_name_or_refuses():
    assert paths.derived("/e/gen-1.json", "/gen-", "/judge-") == "/e/judge-1.json"
    assert (
        paths.derived("/e/score-1.json", r"/(?:score|transcripts)-", "/rated-") == "/e/rated-1.json"
    )
    with pytest.raises(SystemExit, match="changes nothing"):
        paths.derived("/e/judge-1.json", "/gen-", "/judge-")
