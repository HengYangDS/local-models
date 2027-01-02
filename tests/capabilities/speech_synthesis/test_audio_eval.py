"""The TTS evaluation writes each finished row before the next item runs."""

import json
import runpy
import sys
import types
from pathlib import Path
from types import SimpleNamespace

import pytest

from local_models.core import fixtures, paths

SCRIPT = Path(paths.scripts("speech-synthesis")) / "audio_eval.py"


def load(monkeypatch, tmp_path):
    class Array(list):
        def reshape(self, *shape):
            return self

    numpy = types.ModuleType("numpy")
    numpy.array = lambda x: Array(x)
    numpy.concatenate = lambda parts: Array(v for part in parts for v in part)
    monkeypatch.setitem(sys.modules, "numpy", numpy)
    stub = types.ModuleType("mlx_audio.audio_io")
    for name in ("mlx_audio", "mlx_audio.stt", "mlx_audio.tts"):
        monkeypatch.setitem(sys.modules, name, types.ModuleType(name))
    stt_utils = types.ModuleType("mlx_audio.stt.utils")
    tts_utils = types.ModuleType("mlx_audio.tts.utils")
    for name, module in (
        ("mlx_audio.audio_io", stub),
        ("mlx_audio.stt.utils", stt_utils),
        ("mlx_audio.tts.utils", tts_utils),
    ):
        monkeypatch.setitem(sys.modules, name, module)
    stub.write = lambda path, audio, sr: Path(path).write_bytes(b"")
    mx = types.ModuleType("mlx.core")
    mx.get_peak_memory = lambda: 6_200_000_000
    monkeypatch.setitem(sys.modules, "mlx", types.ModuleType("mlx"))
    monkeypatch.setitem(sys.modules, "mlx.core", mx)
    monkeypatch.setattr(paths, "evidence", lambda name: str(tmp_path))
    monkeypatch.setattr(sys, "path", list(sys.path))
    return stub, stt_utils, tts_utils


def test_rows_survive_a_failure_at_the_next_item(monkeypatch, tmp_path):
    stub, stt_utils, tts_utils = load(monkeypatch, tmp_path)
    monkeypatch.setattr(sys, "argv", ["audio_eval.py"])

    class TTS:
        def generate(self, text, lang_code, verbose):
            return [SimpleNamespace(audio=[0.0, 0.0, 0.0, 0.0], sample_rate=4)]

    class ASR:
        calls = 0

        def generate(self, audio, language):
            ASR.calls += 1
            if ASR.calls == 2:
                raise RuntimeError("model died")
            return SimpleNamespace(text="请把收货地址改成杭州市滨江区江南大道三百八十八号")

    tts_utils.load_model = lambda model: TTS()
    stt_utils.load_model = lambda model: ASR()
    with pytest.raises(RuntimeError, match="model died"):
        runpy.run_path(str(SCRIPT), run_name="__main__")
    files = list(tmp_path.glob("audio_eval-*.rows.jsonl"))
    rows = [json.loads(line) for line in files[0].read_text(encoding="utf-8").splitlines()]
    assert [r["part"] for r in rows].count("tts") == 5
    assert [r["part"] for r in rows].count("asr") == 1


def test_clone_round_trip_speaks_in_the_fixture_voice(monkeypatch, tmp_path):
    stub, stt_utils, tts_utils = load(monkeypatch, tmp_path)
    monkeypatch.setattr(sys, "argv", ["audio_eval.py", "--clone"])
    calls = []

    class TTS:
        def generate(self, **kwargs):
            calls.append(kwargs)
            return [SimpleNamespace(audio=[0.0, 0.0, 0.0, 0.0], sample_rate=4)]

    class ASR:
        def generate(self, audio, language):
            return SimpleNamespace(text="请把收货地址改成杭州市滨江区江南大道三百八十八号")

    tts_utils.load_model = lambda model: TTS()
    stt_utils.load_model = lambda model: ASR()
    runpy.run_path(str(SCRIPT), run_name="__main__")
    spec = fixtures.load("tts/clone-reference")
    assert len(calls) == 5
    assert all(c["ref_text"] == spec["text"] for c in calls)
    assert all(c["ref_audio"].endswith("fixtures/tts/clone-reference.wav") for c in calls)
    files = list(tmp_path.glob("audio_eval-*.rows.jsonl"))
    rows = [json.loads(line) for line in files[0].read_text(encoding="utf-8").splitlines()]
    assert all(r["clone"] for r in rows if r["part"] == "tts")
    memory = [r for r in rows if r["part"] == "memory"]
    assert len(memory) == 1 and memory[0]["clone"] is True and memory[0]["mlx_peak_gb"] == 6.2


def test_the_default_round_trip_passes_no_reference(monkeypatch, tmp_path):
    stub, stt_utils, tts_utils = load(monkeypatch, tmp_path)
    monkeypatch.setattr(sys, "argv", ["audio_eval.py"])
    calls = []

    class TTS:
        def generate(self, **kwargs):
            calls.append(kwargs)
            return [SimpleNamespace(audio=[0.0, 0.0, 0.0, 0.0], sample_rate=4)]

    class ASR:
        def generate(self, audio, language):
            return SimpleNamespace(text="会议改到明天下午三点地点还是十二楼的大会议室")

    tts_utils.load_model = lambda model: TTS()
    stt_utils.load_model = lambda model: ASR()
    runpy.run_path(str(SCRIPT), run_name="__main__")
    assert len(calls) == 5
    assert all("ref_audio" not in c and "ref_text" not in c for c in calls)
