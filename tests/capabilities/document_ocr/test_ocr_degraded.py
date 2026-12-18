"""The degraded-page script's geometry, variant names and reply scoring, without PIL."""

import importlib.util
import json
import types
from pathlib import Path

import pytest

from local_models.core import paths

SCRIPT = Path(paths.scripts("document-ocr")) / "ocr_degraded.py"


def load(monkeypatch):
    pil = types.ModuleType("PIL")
    pil.Image = types.SimpleNamespace(PERSPECTIVE=0, BICUBIC=0, LANCZOS=0)
    pil.ImageFilter = types.SimpleNamespace(GaussianBlur=lambda radius: None)
    monkeypatch.setitem(__import__("sys").modules, "PIL", pil)
    spec = importlib.util.spec_from_file_location("ocr_degraded_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_perspective_pulls_the_top_edge_in_and_down(monkeypatch):
    corners = load(monkeypatch).perspective_corners(1000, 1000, 0.05, 0.06)
    # Top corners share the lowered y; bottom corners stay at the page's own edge.
    assert corners == [(50, 60), (950, 60), (1000, 1000), (0, 1000)]


def test_variants_refuses_an_unknown_name(monkeypatch):
    module = load(monkeypatch)
    with pytest.raises(SystemExit, match="unknown variant"):
        module.variants("tilt-3")


def test_a_scored_variant_survives_a_failure_at_the_next_one(monkeypatch, tmp_path):
    module = load(monkeypatch)
    module.TRUTH, module.OUT = tmp_path / "truth.txt", tmp_path / "ocr"
    module.TRUTH.write_text("hello")
    replies = iter([({"response": "hello", "done_reason": "stop"}, 0.5)])

    def ocr(image):
        try:
            return next(replies)
        except StopIteration:
            raise RuntimeError("daemon down") from None

    monkeypatch.setattr(module, "variants", lambda only: [("clean", None), ("tilt3", None)])
    monkeypatch.setattr(module, "ocr", ocr)
    monkeypatch.setattr(__import__("sys"), "argv", ["ocr_degraded.py"])
    module.main()
    rows = [
        json.loads(line)
        for line in next(tmp_path.glob("ocr-*.rows.jsonl")).read_text().splitlines()
    ]
    assert [row["status"] for row in rows] == ["ok", "error"]
    assert rows[0]["char_accuracy"] == 1.0 and "daemon down" in rows[1]["error"]
    written = json.loads(next(tmp_path.glob("ocr-*.out")).read_text())
    assert len(written["rows"]) == 2


def test_main_refuses_an_unknown_variant_before_writing_anything(monkeypatch, tmp_path, capsys):
    module = load(monkeypatch)
    module.TRUTH, module.OUT = tmp_path / "truth.txt", tmp_path / "ocr"
    monkeypatch.setattr(__import__("sys"), "argv", ["ocr_degraded.py", "tilt-3"])
    with pytest.raises(SystemExit, match="unknown variant"):
        module.main()
    assert sorted(p.name for p in tmp_path.iterdir()) == []
    assert capsys.readouterr().out == ""


def test_a_truncated_or_empty_reply_is_not_scored_as_a_misreading(monkeypatch):
    score_reply = load(monkeypatch).score_reply
    ok = score_reply({"response": "hello", "done_reason": "stop"}, "hello")
    assert ok["status"] == "ok" and ok["char_accuracy"] == 1.0
    assert ok["text"] == "hello"
    cut = score_reply({"response": "hel", "done_reason": "length"}, "hello")
    assert cut["status"] == "truncated" and cut["char_accuracy"] is None
    empty = score_reply({"response": "", "done_reason": "stop"}, "hello")
    assert empty["status"] == "empty" and empty["char_accuracy"] is None
