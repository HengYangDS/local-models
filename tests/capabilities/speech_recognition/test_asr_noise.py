"""asr_noise: finished rows survive a failed clip, and bad arguments are refused."""

import json
import sys
import types

import pytest


def stub_runtime(monkeypatch):
    """numpy and mlx_audio stand-ins, so the script imports without its runtime libraries."""
    numpy = types.ModuleType("numpy")
    numpy.ndarray = object
    numpy.float32 = float
    audio_io = types.ModuleType("mlx_audio.audio_io")
    audio_io.write = lambda *a, **k: None
    stt = types.ModuleType("mlx_audio.stt.utils")
    stt.load_audio = lambda *a, **k: []
    stt.load_model = lambda *a, **k: None
    mlx_audio = types.ModuleType("mlx_audio")
    mlx_audio.audio_io, mlx_audio.stt = audio_io, types.ModuleType("mlx_audio.stt")
    mlx_audio.stt.utils = stt
    for name, module in {
        "numpy": numpy,
        "mlx_audio": mlx_audio,
        "mlx_audio.audio_io": audio_io,
        "mlx_audio.stt": mlx_audio.stt,
        "mlx_audio.stt.utils": stt,
    }.items():
        monkeypatch.setitem(sys.modules, name, module)


@pytest.fixture
def asr_noise(monkeypatch):
    stub_runtime(monkeypatch)
    from local_models.capabilities.speech_recognition.scripts import asr_noise as module

    return module


def case(kind, snr, expected):
    return {"path": f"/x/{kind}.wav", "expected": expected, "kind": kind, "snr": snr}


def test_a_finished_row_survives_a_failure_at_the_next_clip(asr_noise, monkeypatch, tmp_path):
    heard = iter(["你好世界", "今天天气不错"])

    class Model:
        def generate(self, pcm, language, max_tokens):
            text = next(heard)
            if text == "今天天气不错":
                raise RuntimeError("gpu exploded")
            return types.SimpleNamespace(text=" " + text + " ")

    monkeypatch.setattr(asr_noise, "load_model", lambda path: Model())
    monkeypatch.setattr(asr_noise, "load_audio", lambda path, sr: [0.0] * 1600)
    rows_path = tmp_path / "rows.jsonl"
    cases = [case("clean", None, "你好世界"), case("white", 20.0, "今天天气不错")]
    with pytest.raises(RuntimeError, match="gpu exploded"):
        asr_noise.run_model("0.6b", cases, ["white"], [20.0], str(rows_path))
    saved = [json.loads(line) for line in rows_path.read_text().splitlines()]
    assert saved == [
        {
            "expected": "你好世界",
            "kind": "clean",
            "snr": None,
            "heard": "你好世界",
            **asr_noise.score("你好世界", "你好世界"),
        }
    ]
    assert saved[0]["ref_chars"] == 4


def test_tables_are_derived_from_the_saved_rows(asr_noise):
    rows = [
        {
            **case("clean", None, "你好"),
            "heard": "你好",
            "ref_chars": 2,
            "distance": 0,
            "folded_ref_chars": 2,
            "folded_distance": 0,
        },
        {
            **case("white", 20.0, "你好"),
            "heard": "你号",
            "ref_chars": 2,
            "distance": 1,
            "folded_ref_chars": 2,
            "folded_distance": 1,
        },
    ]
    tables = asr_noise.tables_of(rows, ["white"], [20.0, 10.0])
    assert tables["clean"] == {"n": 1, "cer": 0.0, "cer_folded": 0.0, "empty": 0}
    assert tables["white@20"] == {"n": 1, "cer": 0.5, "cer_folded": 0.5, "empty": 0}
    assert tables["white@10"]["n"] == 0


@pytest.mark.parametrize(
    "argv",
    [
        ["--kinds", "whiet"],
        ["--kinds", ""],
        ["--snrs", "loud"],
        ["--snrs", ""],
        ["--clips", "0"],
    ],
)
def test_main_refuses_bad_arguments(asr_noise, monkeypatch, capsys, argv):
    monkeypatch.setattr(sys, "argv", ["asr_noise.py", *argv])
    with pytest.raises(SystemExit) as error:
        asr_noise.main()
    assert error.value.code == 2
    assert capsys.readouterr().err
