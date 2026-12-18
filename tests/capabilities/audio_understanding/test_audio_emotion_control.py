"""The emotion-control script's open-answer picker, with the sound module stubbed."""

import importlib.util
import re
import sys
import types
from pathlib import Path

from local_models.core import paths

SCRIPT = Path(paths.scripts("audio-understanding")) / "audio_emotion_control.py"


def load(monkeypatch):
    stub = types.ModuleType("stub")
    for name in ("mlx_audio", "mlx_audio.stt", "mlx_audio.stt.utils"):
        monkeypatch.setitem(sys.modules, name, stub)
    for attr in ("load_audio", "load_model"):
        monkeypatch.setattr(stub, attr, None, raising=False)
    understanding = types.ModuleType("audio_understanding")
    understanding.EMOTIONS = [
        "neutral",
        "calm",
        "happy",
        "sad",
        "angry",
        "fearful",
        "disgust",
        "surprised",
    ]
    understanding.words = lambda text: re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)*", text.lower())
    monkeypatch.setitem(sys.modules, "audio_understanding", understanding)
    monkeypatch.setattr(sys, "path", list(sys.path))
    spec = importlib.util.spec_from_file_location("audio_emotion_control_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_open_pick_keeps_calm_and_neutral_apart(monkeypatch):
    pick = load(monkeypatch).open_pick
    assert pick("calm") == "calm"
    assert pick("neutral") == "neutral"
    assert pick("relaxed") == "calm"
    assert pick("I think it sounds angry.") == "angry"
    assert pick("unknown") is None
