"""The lyric unit splitter of the music evaluation, loaded without its runtime libraries."""

import importlib.util
import sys
import types
from pathlib import Path

from local_models.core import paths

SCRIPT = Path(paths.scripts("music-generation")) / "music_eval.py"


def load(monkeypatch):
    monkeypatch.syspath_prepend(paths.scripts("speech-recognition"))
    spec = importlib.util.spec_from_file_location("music_eval_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_lexical_units_splits_arabic_digits_one_per_unit(monkeypatch):
    units = load(monkeypatch).lexical_units
    assert units("15", False, False) == ["1", "5"]
    assert units("十五", False, False) == ["1", "5"]


def test_lexical_units_keeps_who_and_drops_whoa(monkeypatch):
    units = load(monkeypatch).lexical_units
    assert units("who are you", False, False) == ["who", "are", "you"]
    assert units("whoa oh", False, False) == []


def test_a_mixed_lyric_converts_han_to_pinyin_on_both_sides(monkeypatch):
    lex = load(monkeypatch).lexical_units
    pypinyin = types.ModuleType("pypinyin")
    pypinyin.lazy_pinyin = lambda run: [{"我": "wo", "爱": "ai", "你": "ni"}[ch] for ch in run]
    monkeypatch.setitem(sys.modules, "pypinyin", pypinyin)
    assert lex("[zh]wo3 ai4 ni3", True, False) == ["wo", "ai", "ni"]
    assert lex("我爱你", False, True) == ["wo", "ai", "ni"]
