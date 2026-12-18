"""The Chinese ASR script's FLEURS reader and argument checks, without its runtime libraries."""

import sys

import pytest

from local_models.capabilities.speech_recognition.scripts import asr_zh


def make_fleurs(root, header: bool):
    audio = root / "fleurs" / "audio" / "test"
    audio.mkdir(parents=True)
    (audio / "a.wav").write_bytes(b"")
    (audio / "b.wav").write_bytes(b"")
    rows = [
        "10\ta.wav\t第一句\ttrans\tnum\tFEMALE\tspk",
        "11\tb.wav\t第二句\ttrans\tnum\tMALE\tspk",
    ]
    lines = (
        ["id\tfile_name\traw_transcription\ttranscription\tnum_samples\tgender\tspeaker_id"]
        if header
        else []
    ) + rows
    (root / "fleurs" / "test.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_fleurs_keeps_a_first_line_that_is_a_clip(monkeypatch, tmp_path):
    make_fleurs(tmp_path, header=False)
    monkeypatch.setattr(asr_zh, "ROOT", str(tmp_path))
    rows = asr_zh.fleurs(None)
    assert [r["expected"] for r in rows] == ["第一句", "第二句"]


def test_fleurs_skips_a_header_line(monkeypatch, tmp_path):
    make_fleurs(tmp_path, header=True)
    monkeypatch.setattr(asr_zh, "ROOT", str(tmp_path))
    rows = asr_zh.fleurs(None)
    assert [r["expected"] for r in rows] == ["第一句", "第二句"]


def test_main_refuses_an_unknown_corpus(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["asr_zh.py", "--corpora", "fluers"])
    with pytest.raises(SystemExit) as error:
        asr_zh.main()
    assert error.value.code == 2
    assert "unknown corpora" in capsys.readouterr().err
