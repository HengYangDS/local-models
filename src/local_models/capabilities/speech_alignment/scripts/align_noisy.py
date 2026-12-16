"""Measure the pinned aligner on the same recordings mixed with white noise.

The clean numbers live in align_rescore.out and align_onsets-2.out. This run
keeps the recordings and the sentence starts unchanged, mixes white noise at a
set of signal-to-noise ratios, and scores the same way (each sentence's first
unit found by text, forward only), so every number here sits next to a clean
number measured on exactly the same basis.

The SNR is defined against the speech level of the voiced frames, and the level
actually achieved is read back from the gaps between sentences, where only noise
is present.

Run through the host ticket: it loads the aligner, which is model work.

Surveyed before writing (2026-12-10): tool-survey "带噪录音的字幕强制对齐精度测试"
found no installed skill, library skill or CLI covering it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import json
import os
import resource
import time
import unicodedata

import numpy as np
from mlx_audio.audio_io import read as read_wav
from mlx_audio.audio_io import write as write_wav
from mlx_audio.stt.utils import load_model

from local_models.core.paths import evidence, tool_cache

ALIGNER = tool_cache("narration-aligner")
OUT = evidence("align")
NOISY = f"{OUT}/noisy"
GAP = 0.6
SPEECH_FLOOR_DBFS = -45.0
SNRS = [20, 10, 5, 0]

ZH = [
    "请把收货地址改成杭州市滨江区江南大道三百八十八号。",
    "这款耳机支持IP68防水，单次充电可以续航八个小时。",
    "我上周买的杯子到手就碎了，麻烦尽快给我退款。",
    "会议改到明天下午三点，地点还是十二楼的大会议室。",
    "如果你需要开发票，请在订单详情页填写公司名称和税号。",
]
EN = [
    "Please change the delivery address to 388 Jiangnan Avenue in Hangzhou.",
    "These headphones are water resistant to IP68 and last eight hours on one charge.",
    "The cup I bought last week arrived broken, so please refund it as soon as you can.",
    "The meeting moves to three o'clock tomorrow afternoon, still in the main room on floor "
    "twelve.",
    "If you need an invoice, fill in the company name and tax number on the order page.",
]
ZH_STARTS = [0.6, 5.92, 12.04, 16.08, 20.76]
EN_STARTS = [0.6, 6.56, 12.68, 18.88, 24.68]
CASES = {
    "Chinese": (f"{OUT}/zh.wav", ZH, ZH_STARTS),
    "English": (f"{OUT}/en.wav", EN, EN_STARTS),
}


def norm(text: str) -> str:
    return "".join(ch for ch in text.lower() if unicodedata.category(ch)[0] in ("L", "N"))


def first_unit(sentence: str) -> str:
    for ch in sentence:
        if ch.isalnum():
            return norm(ch if "一" <= ch <= "鿿" else sentence.split()[0])
    return ""


def levels(mono: np.ndarray, rate: int):
    hop = int(0.01 * rate)
    frames = mono[: len(mono) // hop * hop].reshape(-1, hop)
    return np.sqrt((frames**2).mean(axis=1)), hop / rate


def mix(mono: np.ndarray, rate: int, starts: list[float], snr_db: int, seed: int):
    """Scale white noise to the requested SNR against the voiced frames' level."""
    rms, step = levels(mono, rate)
    floor = 10 ** (SPEECH_FLOOR_DBFS / 20)
    speech = float(np.sqrt((rms[rms > floor] ** 2).mean()))
    noise = np.random.default_rng(seed).standard_normal(mono.size).astype(np.float32)
    noise *= speech / (10 ** (snr_db / 20)) / float(np.sqrt((noise**2).mean()))
    mixed = mono + noise

    # Keep the mix inside [-1, 1) without changing the ratio: one factor for both parts.
    peak = float(np.abs(mixed).max())
    if peak > 0.98:
        mixed *= 0.98 / peak

    # The gaps hold noise alone, so the level there is the noise this mix achieved.
    mixed_rms, _ = levels(mixed, rate)
    gaps = []
    for begin in starts:
        i0 = int(round((begin - 0.58) / 0.01))
        i1 = int(round((begin - 0.02) / 0.01))
        gaps.append(mixed_rms[i0:i1])
    noise_level = float(np.sqrt((np.concatenate(gaps) ** 2).mean()))
    return mixed.astype(np.float32), round(20 * np.log10(speech / noise_level), 1)


def score(aligner, path, sentences, starts, language):
    t0 = time.perf_counter()
    result = aligner.generate(
        audio=path,
        text="".join(sentences) if language == "Chinese" else " ".join(sentences),
        language=language,
    )
    elapsed = time.perf_counter() - t0
    items = [
        {"text": i.text, "start": round(i.start_time, 3), "end": round(i.end_time, 3)}
        for i in result.items
    ]

    found, at = [], 0
    for sentence, truth in zip(sentences, starts, strict=False):
        target = first_unit(sentence)
        hit = next((k for k in range(at, len(items)) if norm(items[k]["text"]) == target), None)
        if hit is None:
            found.append({"sentence": sentence[:10], "matched": False})
            continue
        at = hit + 1
        found.append(
            {
                "sentence": sentence[:10],
                "first_unit": items[hit]["text"],
                "aligner_s": items[hit]["start"],
                "error_ms": round((items[hit]["start"] - truth) * 1000),
            }
        )
    errs = [abs(r["error_ms"]) for r in found if "error_ms" in r]
    return {
        "items": len(items),
        "matched": len(errs),
        "align_s": round(elapsed, 2),
        "per_sentence": found,
        "mean_abs_error_ms": round(sum(errs) / len(errs), 1) if errs else None,
        "max_abs_error_ms": max(errs) if errs else None,
    }


def main() -> None:
    os.makedirs(NOISY, exist_ok=True)
    print(
        json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )

    t0 = time.perf_counter()
    aligner = load_model(ALIGNER)
    print(
        json.dumps({"event": "loaded", "seconds": round(time.perf_counter() - t0, 1)}), flush=True
    )

    conditions = []
    for language, (path, sentences, starts) in CASES.items():
        pcm, rate = read_wav(path)
        mono = np.asarray(pcm).reshape(-1).astype(np.float32)
        for snr in SNRS:
            mixed, achieved = mix(mono, rate, starts, snr, seed=snr * 7 + len(language))
            noisy_path = f"{NOISY}/{language.lower()}-{snr}dB.wav"
            write_wav(noisy_path, mixed, rate)
            report = score(aligner, noisy_path, sentences, starts, language)
            conditions.append(
                {
                    "language": language,
                    "requested_snr_db": snr,
                    "achieved_snr_db": achieved,
                    "path": noisy_path,
                    **report,
                }
            )
            print(
                json.dumps(
                    {
                        "event": "condition",
                        "language": language,
                        "snr": snr,
                        "achieved": achieved,
                        "items": report["items"],
                        "matched": report["matched"],
                        "mean_ms": report["mean_abs_error_ms"],
                        "max_ms": report["max_abs_error_ms"],
                    }
                ),
                flush=True,
            )

    out = f"{OUT}/align_noisy-{time.strftime('%H%M%S', time.gmtime())}.out"
    with open(out, "w") as fh:
        json.dump({"conditions": conditions}, fh, ensure_ascii=False, indent=1)
    print(
        json.dumps(
            {
                "event": "wrote",
                "path": out,
                "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2),
            }
        ),
        flush=True,
    )
    print(
        json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )


if __name__ == "__main__":
    main()
