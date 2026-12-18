"""The Chinese answer parser of the sound script, loaded without its runtime libraries."""

import importlib.util
import sys
import types
from pathlib import Path

from local_models.core import paths

SCRIPT = Path(paths.scripts("audio-understanding")) / "audio_zh_sound.py"


def load(monkeypatch):
    stub = types.ModuleType("stub")
    for name in (
        "numpy",
        "mlx_audio",
        "mlx_audio.audio_io",
        "mlx_audio.stt",
        "mlx_audio.stt.utils",
        "mlx_audio.tts",
        "mlx_audio.tts.utils",
    ):
        monkeypatch.setitem(sys.modules, name, stub)
    monkeypatch.setattr(stub, "write", None, raising=False)
    for attr in ("load_audio", "load_model", "load_tts"):
        monkeypatch.setattr(stub, attr, None, raising=False)
    understanding = types.ModuleType("audio_understanding")
    understanding.ENV = ""
    monkeypatch.setitem(sys.modules, "audio_understanding", understanding)
    monkeypatch.setattr(sys, "path", list(sys.path))
    spec = importlib.util.spec_from_file_location("audio_zh_sound_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


OPTIONS = ["dog", "rain", "cat", "car horn", "chirping birds", "wind", "siren"]


def test_pick_zh_names_the_class_a_positive_answer_mentions(monkeypatch):
    pick = load(monkeypatch).pick_zh
    assert pick("雨声", OPTIONS) == "rain"
    assert pick("警笛", OPTIONS) == "siren"
    assert pick("狗叫。", OPTIONS) == "dog"


def test_pick_zh_reads_a_denial_as_silence_or_as_the_clause_it_denies(monkeypatch):
    pick = load(monkeypatch).pick_zh
    assert pick("没有雨声", OPTIONS) == "nothing"
    assert pick("没有其他声音", OPTIONS) == "nothing"
    assert pick("听不到任何声音", OPTIONS) == "nothing"
    assert pick("no rain", OPTIONS) == "nothing"
    assert pick("不是狗叫，是警笛", OPTIONS) == "siren"
    assert pick("有雨声，没有狗叫", OPTIONS) == "rain"
    assert pick("没有雨声，有狗叫", OPTIONS) == "dog"
    assert pick("", OPTIONS) is None
    assert pick("嗯", OPTIONS) is None


def test_pick_zh_prefers_the_longest_term_it_matches(monkeypatch):
    pick = load(monkeypatch).pick_zh
    # "雷雨" contains both 雷 and 雨; the longer term names the storm, not the rain.
    assert pick("雷雨", OPTIONS + ["thunderstorm"]) == "thunderstorm"
    assert pick("雨声", OPTIONS) == "rain"


def test_clip_tag_keeps_the_whole_stem(monkeypatch):
    clip_tag = load(monkeypatch).clip_tag
    assert clip_tag("/x/audio/1-1001-A-40_rain.wav") == "1-1001-A-40_rain"
    assert [clip_tag(p) for p in ("a-b-c.wav", "a-b-d.wav")] == ["a-b-c", "a-b-d"]
