"""asr_noise_analysis reads the cells asr_noise wrote, fractional SNR included."""

import json
import sys

from local_models.capabilities.speech_recognition.scripts import asr_noise_analysis


def logged(capsys):
    """The stderr log records as text lines: the screen carries logs now, stdout stays empty."""
    out, err = capsys.readouterr()
    assert out == ""
    return "\n".join(json.loads(line).get("message", "") for line in err.splitlines())


def report(snr):
    key = f"street@{snr:g}"
    return {
        "clips": 1,
        "kinds": ["street"],
        "snrs": [snr],
        "peak_rss_gb": 1.0,
        "results": [
            {
                "model": "m",
                "audio_s": 1.0,
                "gen_s": 1.0,
                "rtf": 0.1,
                "load_s": 0.5,
                "cells": {
                    "clean": {"n": 1, "cer": 0.1, "cer_folded": 0.1, "empty": 0},
                    key: {"n": 1, "cer": 0.25, "cer_folded": 0.2, "empty": 0},
                },
            }
        ],
        "rows": {
            "m": [
                {
                    "kind": "street",
                    "snr": snr,
                    "expected": "你好",
                    "heard": "你号",
                    "ref_chars": 2,
                }
            ]
        },
    }


def test_a_fractional_snr_is_read_under_the_key_asr_noise_wrote(monkeypatch, tmp_path, capsys):
    path = tmp_path / "asr_noise-000000.out"
    path.write_text(json.dumps(report(2.5)))
    monkeypatch.setattr(sys, "argv", ["asr_noise_analysis.py", str(path)])
    asr_noise_analysis.main()
    out = logged(capsys)
    assert "2.5dB" in out
    assert "0.2500" in out
    assert "doubles clean at: 2.5 dB; worst 2.5 dB -> 0.2500" in out
