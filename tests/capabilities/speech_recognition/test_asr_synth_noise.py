"""asr_synth_noise: a finished row survives a failed clip, and the cells follow the rows."""

import json
import sys
import types
from pathlib import Path
from types import SimpleNamespace

import pytest


class Array(list):
    def reshape(self, *shape):
        return self

    def astype(self, dtype):
        return self


def stub_runtime(monkeypatch):
    """numpy and mlx_audio stand-ins, so the script imports without its runtime libraries."""
    numpy = types.ModuleType("numpy")
    numpy.ndarray = object
    numpy.float32 = float
    numpy.array = lambda x: Array(x)
    numpy.concatenate = lambda parts: Array(v for part in parts for v in part)

    class Rng:
        def standard_normal(self, n):
            return Array([0.0] * n)

    numpy.random = types.SimpleNamespace(default_rng=lambda seed: Rng())
    audio_io = types.ModuleType("mlx_audio.audio_io")
    audio_io.write = lambda path, audio, sr: Path(path).write_bytes(b"")
    stt = types.ModuleType("mlx_audio.stt.utils")
    stt.load_audio = lambda path, sr: path
    stt.load_model = lambda *a, **k: None
    tts = types.ModuleType("mlx_audio.tts.utils")
    tts.load_model = lambda *a, **k: None
    mlx_audio = types.ModuleType("mlx_audio")
    mlx_audio.audio_io, mlx_audio.stt, mlx_audio.tts = (
        audio_io,
        types.ModuleType("mlx_audio.stt"),
        types.ModuleType("mlx_audio.tts"),
    )
    mlx_audio.stt.utils, mlx_audio.tts.utils = stt, tts
    for name, module in {
        "numpy": numpy,
        "mlx_audio": mlx_audio,
        "mlx_audio.audio_io": audio_io,
        "mlx_audio.stt": mlx_audio.stt,
        "mlx_audio.stt.utils": stt,
        "mlx_audio.tts": mlx_audio.tts,
        "mlx_audio.tts.utils": tts,
    }.items():
        monkeypatch.setitem(sys.modules, name, module)


@pytest.fixture
def synth_noise(monkeypatch, tmp_path):
    stub_runtime(monkeypatch)
    from local_models.capabilities.speech_recognition.scripts import (
        asr_synth_noise as module,
    )

    monkeypatch.setattr(module, "OUT", str(tmp_path / "noisy"))
    monkeypatch.setattr(module, "RESULTS", str(tmp_path / "results"))
    monkeypatch.setattr(module, "TTS_SNAPSHOT", tmp_path)
    monkeypatch.setattr(module, "write_wav", lambda path, audio, sr: Path(path).write_bytes(b""))
    monkeypatch.setattr(module.asr_noise, "mix", lambda speech, bed, snr: (speech, snr))
    return module


class TTS:
    def generate(self, text, lang_code, verbose):
        return [SimpleNamespace(audio=[0.0] * 4, sample_rate=4)]


def install(synth_noise, monkeypatch, heard):
    monkeypatch.setattr(synth_noise, "load_tts", lambda model: TTS())
    monkeypatch.setattr(synth_noise, "load_audio", lambda path, sr: path)
    monkeypatch.setattr(synth_noise, "load_model", lambda path: heard)


def test_a_finished_row_survives_a_failure_at_the_next_clip(synth_noise, monkeypatch, tmp_path):
    calls = 0

    class Model:
        def generate(self, pcm, language, max_tokens):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise RuntimeError("gpu exploded")
            return SimpleNamespace(text=" 你好 ")

    install(synth_noise, monkeypatch, Model())
    with pytest.raises(RuntimeError, match="gpu exploded"):
        synth_noise.main()
    files = list((tmp_path / "results").glob("asr_synth_noise-*.rows.jsonl"))
    saved = [json.loads(line) for line in files[0].read_text(encoding="utf-8").splitlines()]
    assert len(saved) == 1
    assert saved[0]["condition"] == "clean" and saved[0]["i"] == 1
    assert saved[0]["heard"] == "你好"
    assert saved[0]["cer"] == 1.0
    assert not list((tmp_path / "results").glob("asr_synth_noise-*.out"))


def test_a_mix_without_a_measured_ratio_stops_the_run(synth_noise, monkeypatch, tmp_path):
    install(synth_noise, monkeypatch, None)
    monkeypatch.setattr(synth_noise.asr_noise, "mix", lambda speech, bed, snr: (speech, None))
    events = []
    monkeypatch.setattr(
        synth_noise.screen, "event", lambda name, **fields: events.append((name, fields))
    )
    with pytest.raises(RuntimeError, match="no measured ratio"):
        synth_noise.main()
    start = dict(events)["start"]
    assert start["clips"] == 4 * len(synth_noise.SENTENCES)
    assert start["ref_chars"] == 114
    assert not list((tmp_path / "results").glob("asr_synth_noise-*.out"))


def test_cells_are_the_saved_rows_by_condition(synth_noise, monkeypatch, tmp_path):
    class Model:
        def generate(self, pcm, language, max_tokens):
            if "clean" in pcm:
                return SimpleNamespace(
                    text=synth_noise.SENTENCES[int(pcm.rsplit("_", 1)[1].split(".")[0]) - 1]
                )
            return SimpleNamespace(text="完全不同的识别结果")

    install(synth_noise, monkeypatch, Model())
    synth_noise.main()
    out = json.loads(
        next((tmp_path / "results").glob("asr_synth_noise-*.out")).read_text(encoding="utf-8")
    )
    assert list(out["cells"]) == ["clean", "20 dB", "10 dB", "5 dB"]
    assert out["cells"]["clean"]["cer"] == 0.0
    assert out["cells"]["clean"]["distance"] == 0
    assert out["cells"]["20 dB"]["distance"] > 0
    assert out["cells"]["20 dB"]["measured_snr"] == [20.0]
    assert len(out["rows"]) == 4 * len(synth_noise.SENTENCES)
    assert out["seed"] == synth_noise.SEED
