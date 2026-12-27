"""align_onsets: the waveform bounds and the start and end errors; align_eval keeps the end."""

import importlib.util
import json
import os
import sys
import types
from pathlib import Path
from types import SimpleNamespace

import pytest

from local_models.core import paths

SCRIPTS = Path(paths.scripts("speech-alignment"))


def load_script(monkeypatch, name):
    stub = types.ModuleType("stub")
    stub.ndarray = object
    stub.float32 = float
    for mod in (
        "numpy",
        "mlx_audio",
        "mlx_audio.audio_io",
        "mlx_audio.stt",
        "mlx_audio.stt.utils",
        "mlx_audio.tts",
        "mlx_audio.tts.utils",
    ):
        monkeypatch.setitem(sys.modules, mod, stub)
    for attr in ("read", "write", "read_wav", "write_wav", "load_model", "load_tts"):
        monkeypatch.setattr(stub, attr, None, raising=False)
    monkeypatch.setattr(sys, "path", list(sys.path))
    spec = importlib.util.spec_from_file_location(f"{name}_under_test", SCRIPTS / name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def report():
    return {
        "language": "Chinese",
        "per_sentence": [
            {
                "first_unit": "请",
                "last_unit": "号",
                "truth_s": 0.25,
                "aligner_s": 0.28,
                "aligner_end_s": 0.39,
            },
            {
                "first_unit": "这",
                "last_unit": "时",
                "truth_s": 0.65,
                "aligner_s": 0.64,
                "aligner_end_s": 0.86,
            },
        ],
    }


def test_bounds_are_the_first_and_last_frame_above_the_threshold(monkeypatch):
    module = load_script(monkeypatch, "align_onsets.py")
    rms = [0.0] * 100
    for i in range(30, 40):
        rms[i] = 1.0
    assert module.bounds(rms, 0.5, 0.25, 0.6, 0.01) == (0.30, 0.40)
    assert module.bounds([0.0] * 100, 0.5, 0.25, 0.6, 0.01) is None


def test_score_compares_the_aligner_start_and_end_with_the_waveform(monkeypatch):
    module = load_script(monkeypatch, "align_onsets.py")
    rms = [0.0] * 100
    for i in range(30, 40):
        rms[i] = 1.0
    for i in range(70, 80):
        rms[i] = 1.0
    scored = module.score(report(), rms, 0.01, 0.9, 0.5)
    first, second = scored["rows"]
    assert first["onset_s"] == 0.30 and first["offset_s"] == 0.40
    assert first["start_error_ms"] == -20 and first["end_error_ms"] == -10
    assert second["onset_s"] == 0.70 and second["offset_s"] == 0.80
    assert second["start_error_ms"] == -60 and second["end_error_ms"] == 60
    assert scored["start_mean_ms"] == 40.0 and scored["start_max_ms"] == 60
    assert scored["end_mean_ms"] == 35.0 and scored["end_max_ms"] == 60


def test_report_file_takes_the_newest_synthetic_report_and_skips_a_log(monkeypatch, tmp_path):
    module = load_script(monkeypatch, "align_onsets.py")
    monkeypatch.setattr(module, "OUT", str(tmp_path))
    old = tmp_path / "align_synthetic-010000.out"
    new = tmp_path / "align_synthetic-020000.out"
    log = tmp_path / "align_synthetic-030000.out"
    old.write_text(json.dumps({"reports": []}))
    new.write_text(json.dumps({"reports": []}))
    log.write_text("2026-12-17 16:38 QUEUEING\nNO PRECHECK: log, not JSON\n")
    os.utime(old, (1, 1))
    os.utime(new, (2, 2))
    os.utime(log, (3, 3))
    assert module.report_file() == str(new)


def test_score_marks_an_unvoiced_sentence_and_stops_when_none_is_voiced(monkeypatch):
    module = load_script(monkeypatch, "align_onsets.py")
    rms = [0.0] * 100
    for i in range(30, 40):
        rms[i] = 1.0
    scored = module.score(report(), rms, 0.01, 0.9, 0.5)
    assert scored["rows"][1] == {"sentence": 2, "voiced": False}
    assert scored["start_max_ms"] == 20
    with pytest.raises(RuntimeError, match="bounds: no voiced sentence"):
        module.score(report(), [0.0] * 100, 0.01, 0.9, 0.5)


def test_align_eval_records_the_last_unit_and_its_end(monkeypatch):
    module = load_script(monkeypatch, "align_eval.py")
    items = [
        SimpleNamespace(text="一", start_time=0.08, end_time=0.16),
        SimpleNamespace(text="二", start_time=0.16, end_time=0.32),
        SimpleNamespace(text="三", start_time=0.64, end_time=0.80),
    ]
    aligner = SimpleNamespace(generate=lambda **kw: SimpleNamespace(items=items))
    got = module.score(aligner, "x.wav", "一二三", [0.0, 0.6], 1.0, "Chinese", ["一二", "三"])
    assert got["units_expected"] == 3 and got["items"] == 3
    first, second = got["per_sentence"]
    assert first["last_unit"] == "二" and first["aligner_end_s"] == 0.32
    assert second["last_unit"] == "三" and second["aligner_end_s"] == 0.8
    with pytest.raises(RuntimeError, match="bounds"):
        module.score(
            SimpleNamespace(generate=lambda **kw: SimpleNamespace(items=items[:2])),
            "x.wav",
            "一二三",
            [0.0, 0.6],
            1.0,
            "Chinese",
            ["一二", "三"],
        )
    with pytest.raises(RuntimeError, match="bounds"):
        module.score(aligner, "x.wav", "一二三", [0.0], 1.0, "Chinese", ["一二", "三"])
