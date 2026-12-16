import json
import plistlib

import pytest

from local_models.core import pins


def test_plist_with_json_inside(tmp_path):
    path = tmp_path / "agent.plist"
    body = json.dumps({"keep_alive": "15m", "options": {"draft_num_predict": 4}})
    path.write_bytes(plistlib.dumps({"EnvironmentVariables": {"MODEL": "qwen", "BODY": body}}))
    assert pins.read(str(path), "EnvironmentVariables.MODEL") == "qwen"
    assert pins.read(str(path), "EnvironmentVariables.BODY.keep_alive") == "15m"
    assert pins.read(str(path), "EnvironmentVariables.BODY.options.draft_num_predict") == 4
    with pytest.raises(pins.Unreadable, match="stopped at 'nope'"):
        pins.read(str(path), "EnvironmentVariables.nope")
    with pytest.raises(pins.Unreadable, match="not JSON"):
        pins.read(str(path), "EnvironmentVariables.MODEL.x")


def test_json_and_toml(tmp_path):
    (tmp_path / "c.json").write_text('{"model": "ollama/q"}', encoding="utf-8")
    (tmp_path / "c.toml").write_text('[judge]\nargs = ["a"]\n', encoding="utf-8")
    assert pins.read(str(tmp_path / "c.json"), "model") == "ollama/q"
    assert pins.read(str(tmp_path / "c.toml"), "judge.args") == ["a"]


def test_missing_and_malformed_files(tmp_path):
    with pytest.raises(pins.Unreadable, match="missing"):
        pins.read(str(tmp_path / "absent.json"), "k")
    (tmp_path / "bad.json").write_text("{", encoding="utf-8")
    with pytest.raises(pins.Unreadable, match="bad.json"):
        pins.read(str(tmp_path / "bad.json"), "k")


def test_python_constants(tmp_path):
    source = tmp_path / "m.py"
    source.write_text(
        'MODEL = "q:1"\nOPTIONS: dict = {"draft": 4}\nDYNAMIC = len("x")\n', encoding="utf-8"
    )
    assert pins.read(str(source), "MODEL") == "q:1"
    assert pins.read(str(source), "OPTIONS.draft") == 4
    with pytest.raises(pins.Unreadable, match="DYNAMIC"):
        pins.read(str(source), "DYNAMIC")
    (tmp_path / "broken.py").write_text("x = (", encoding="utf-8")
    with pytest.raises(pins.Unreadable, match="broken.py"):
        pins.read(str(tmp_path / "broken.py"), "x")
