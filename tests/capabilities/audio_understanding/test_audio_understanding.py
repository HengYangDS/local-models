"""The audio-understanding script's answer picker and its refusal of an empty corpus."""

import json
import sys
import types

import pytest


@pytest.fixture
def au(monkeypatch):
    stub = types.ModuleType("mlx_audio.stt.utils")
    stub.load_audio = stub.load_model = lambda *a, **k: None
    monkeypatch.setitem(sys.modules, "mlx_audio", types.ModuleType("mlx_audio"))
    monkeypatch.setitem(sys.modules, "mlx_audio.stt", types.ModuleType("mlx_audio.stt"))
    monkeypatch.setitem(sys.modules, "mlx_audio.stt.utils", stub)
    from local_models.capabilities.audio_understanding.scripts import audio_understanding

    return audio_understanding


def test_words_keeps_apostrophes_and_drops_quotes(au):
    assert au.words("It's a 'dog', not a dog’s toy.") == [
        "it's",
        "a",
        "dog",
        "not",
        "a",
        "dog",
        "s",
        "toy",
    ]


def test_pick_reads_whole_words_and_refuses_two_options(au):
    assert au.pick("dog", ["dog", "cat"]) == "dog"
    assert au.pick("The sound of a dog barking.", ["dog", "cat"]) == "dog"
    assert au.pick("birds chirping", ["chirping birds", "dog"]) == "chirping birds"
    assert au.pick("a window closing", ["wind", "dog"]) is None
    assert au.pick("dog or cat", ["dog", "cat"]) is None
    assert au.pick("dog, cat", ["dog", "cat"]) is None


def test_speech_cases_resolves_clips_beside_the_manifest(au, monkeypatch, tmp_path):
    (tmp_path / "manifest.json").write_text(
        json.dumps([{"path": "/old/host/real/clip.flac", "text": "hello"}])
    )
    monkeypatch.setattr(au, "ASR", str(tmp_path))
    assert au.speech_cases() == [{"path": str(tmp_path / "clip.flac"), "expected": "hello"}]


def test_main_refuses_an_empty_corpus_before_loading_the_model(au, monkeypatch):
    loaded = []
    monkeypatch.setattr(au, "esc_cases", lambda: [])
    monkeypatch.setattr(au, "emotion_cases", lambda: [{"path": "a.wav", "expected": "calm"}])
    monkeypatch.setattr(au, "speech_cases", lambda: [{"path": "b.wav", "expected": "你好"}])
    monkeypatch.setattr(au, "load_model", lambda path: loaded.append(path))
    with pytest.raises(SystemExit, match="no ESC-50 cases found"):
        au.main()
    assert loaded == []


def test_run_emotion_refuses_an_empty_corpus(au, monkeypatch):
    monkeypatch.setattr(au, "emotion_cases", lambda: [])
    with pytest.raises(SystemExit, match="no RAVDESS clips"):
        au.run_emotion(object())
