"""The noisy-alignment script's SNR arithmetic and per-language seeds, without its runtime."""

import importlib.util
import json
import math
import sys
import types
from pathlib import Path

from local_models.core import paths

SCRIPT = Path(paths.scripts("speech-alignment")) / "align_noisy.py"


def load(monkeypatch):
    return load_script(monkeypatch, "align_noisy.py")


def test_achieved_snr_applies_the_peak_guard_factor_to_speech(monkeypatch):
    module = load(monkeypatch)
    expected = round(20 * math.log10(1.0 * 0.5 / 0.1), 1)
    assert module.achieved_snr(1.0, 0.1, 0.5) == expected == 14.0
    assert module.achieved_snr(1.0, 0.1) == 20.0


def test_each_language_gets_its_own_noise_seed(monkeypatch):
    module = load(monkeypatch)
    for snr in module.SNRS:
        seeds = {snr * 7 + module.NOISE_SEEDS[name] for name in module.CASES}
        assert len(seeds) == len(module.CASES)


def test_noisy_cases_come_from_fresh_synthesis_not_fixed_starts(monkeypatch):
    module = load(monkeypatch)
    built = sys.modules["align_eval"]
    assert module.CASES == {"Chinese": (built.ZH, "zh"), "English": (built.EN, "en")}
    assert not hasattr(module, "ZH_STARTS") and not hasattr(module, "EN_STARTS")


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
    script = Path(paths.scripts("speech-alignment")) / name
    spec = importlib.util.spec_from_file_location(f"{name}_under_test", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_align_eval_keeps_english_sentences_apart(monkeypatch):
    module = load_script(monkeypatch, "align_eval.py")
    assert module.transcript(["one.", "Two."], "en") == "one. Two."
    assert module.transcript(["第一。", "第二。"], "zh") == "第一。第二。"


def test_align_real_resolves_clips_beside_the_manifest(monkeypatch, tmp_path):
    module = load_script(monkeypatch, "align_real.py")
    monkeypatch.setattr(module, "OUT", str(tmp_path))
    (tmp_path / "manifest.json").write_text(
        json.dumps([{"path": "/old/host/real/clip.flac", "text": "hello"}])
    )
    assert module.librispeech() == [(str(tmp_path / "clip.flac"), "hello")]


def test_align_real2_counts_only_compared_positions(monkeypatch):
    module = load_script(monkeypatch, "align_real2.py")
    # Four expected units, only two items returned, both matching: two read as expected.
    items = [{"text": "一", "start": 1.0, "end": 1.5}, {"text": "二", "start": 1.5, "end": 2.0}]
    report = module.score(items, ["一二三四"], [0.0], [None])
    assert report["units_expected"] == 4
    assert report["items_reading_as_expected"] == 2
