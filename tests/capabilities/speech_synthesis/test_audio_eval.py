"""The TTS evaluation writes each finished row before the next item runs."""

import json
import runpy
import sys
import types
from pathlib import Path
from types import SimpleNamespace

import pytest

from local_models.core import paths

SCRIPT = Path(paths.scripts("speech-synthesis")) / "audio_eval.py"


def test_rows_survive_a_failure_at_the_next_item(monkeypatch, tmp_path):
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

    stub.write = lambda path, audio, sr: Path(path).write_bytes(b"")
    tts_utils.load_model = lambda model: TTS()
    stt_utils.load_model = lambda model: ASR()
    monkeypatch.setattr(paths, "evidence", lambda name: str(tmp_path))
    monkeypatch.setattr(sys, "path", list(sys.path))
    with pytest.raises(RuntimeError, match="model died"):
        runpy.run_path(str(SCRIPT), run_name="__main__")
    files = list(tmp_path.glob("audio_eval-*.rows.jsonl"))
    rows = [json.loads(line) for line in files[0].read_text(encoding="utf-8").splitlines()]
    assert [r["part"] for r in rows].count("tts") == 5
    assert [r["part"] for r in rows].count("asr") == 1
