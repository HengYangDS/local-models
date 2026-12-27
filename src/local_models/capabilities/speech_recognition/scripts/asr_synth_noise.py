"""Measure the five synthesized sentences under white noise on the current mlx-audio.

The 2026-12-09 page records five Chinese sentences made by the TTS round trip, mixed with
white noise at 20, 10 and 5 dB and recognized by Qwen3-ASR-0.6B: 2.63% clean and at 20 and
10 dB, 4.39% at 5 dB. This evaluation repeats that check on the release now installed: it
synthesizes the same five sentences with the round trip's voice, mixes white noise by RMS at
the same levels (noise generated first, its RMS measured, then scaled), and transcribes the
clean and noisy clips with the 0.6B recognizer.

Model work on the GPU, so it runs through the host ticket.

Surveyed before writing (2026-12-27): tool-survey "合成语音加白噪声的中文语音识别字错率复测" found
no installed skill, library skill or CLI covering it; the mixing rule and the scoring are
imported from asr_noise.py.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import json
import resource
import time

import asr_noise  # the mixing rule and the scoring
import asr_zh  # the normaliser, for the reference count
import numpy as np
from mlx_audio.audio_io import write as write_wav
from mlx_audio.stt.utils import load_audio, load_model
from mlx_audio.tts.utils import load_model as load_tts

from local_models.core import catalog, screen
from local_models.core.paths import evidence, tool_cache

TTS = catalog.load().models["qwen3-tts-1-7b"]
TTS_MODEL = TTS.id
TTS_SNAPSHOT = TTS.snapshot()
ASR_MODEL = tool_cache("narration-recognizer")
OUT = evidence("noisy")
RESULTS = evidence("asr-zh") + "/results"
SNRS = [20.0, 10.0, 5.0]
SEED = 20261209
SENTENCES = [
    "请把收货地址改成杭州市滨江区江南大道三百八十八号。",
    "这款耳机支持IP68防水，单次充电可以续航八个小时。",
    "我上周买的杯子到手就碎了，麻烦尽快给我退款。",
    "会议改到明天下午三点，地点还是十二楼的大会议室。",
    "如果你需要开发票，请在订单详情页填写公司名称和税号。",
]


def white(length: int, rng: np.random.Generator) -> np.ndarray:
    """One white-noise bed of the utterance's length."""
    return rng.standard_normal(length).astype(np.float32)


def main() -> None:
    ref_chars = sum(len(asr_zh.normalise(text)) for text in SENTENCES)
    if not SENTENCES or not ref_chars or not TTS_SNAPSHOT.is_dir():
        raise RuntimeError(
            f"bounds: sentences={len(SENTENCES)} ref_chars={ref_chars} tts={TTS_SNAPSHOT}"
        )
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(RESULTS, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    run_dir = f"{OUT}/run-{stamp}"
    os.makedirs(run_dir)
    screen.event(
        "start",
        sentences=len(SENTENCES),
        clips=len(SENTENCES) * (1 + len(SNRS)),
        ref_chars=ref_chars,
        snrs=SNRS,
        seed=SEED,
    )

    t0 = time.perf_counter()
    tts = load_tts(str(TTS_SNAPSHOT))
    tts_load_s = time.perf_counter() - t0
    screen.info(f"TTS load {tts_load_s:.1f}s")

    cases = []
    rng = np.random.default_rng(SEED)
    for index, text in enumerate(SENTENCES, 1):
        t1 = time.perf_counter()
        chunks = list(tts.generate(text=text, lang_code="zh", verbose=False))
        gen_s = time.perf_counter() - t1
        speech = np.concatenate([np.array(c.audio).reshape(-1) for c in chunks])
        sr = chunks[0].sample_rate
        seconds = len(speech) / sr
        screen.info(
            f"TTS {index}: {gen_s:.2f}s for {seconds:.2f}s audio  RTF={gen_s / seconds:.2f}"
        )
        clean_path = f"{run_dir}/clean_{index}.wav"
        write_wav(clean_path, speech, sr)
        cases.append(
            {
                "path": clean_path,
                "i": index,
                "condition": "clean",
                "snr": None,
                "measured_snr": None,
                "seconds": round(seconds, 2),
                "expected": text,
                "gen_s": round(gen_s, 2),
            }
        )
        for snr in SNRS:
            mixed, reached = asr_noise.mix(speech, white(len(speech), rng), snr)
            if reached is None:
                raise RuntimeError(f"bounds: no measured ratio for sentence {index} at {snr:g} dB")
            path = f"{run_dir}/snr{snr:g}_{index}.wav"
            write_wav(path, mixed, sr)
            cases.append(
                {
                    "path": path,
                    "i": index,
                    "condition": f"{snr:g} dB",
                    "snr": snr,
                    "measured_snr": round(reached, 2),
                    "seconds": round(seconds, 2),
                    "expected": text,
                }
            )

    t0 = time.perf_counter()
    asr = load_model(ASR_MODEL)
    asr_load_s = time.perf_counter() - t0
    screen.info(f"ASR load {asr_load_s:.1f}s")

    rows = []
    rows_path = f"{RESULTS}/asr_synth_noise-{stamp}.rows.jsonl"
    for case in cases:
        pcm = load_audio(case["path"], sr=16000)
        t1 = time.perf_counter()
        heard = asr.generate(pcm, language="Chinese", max_tokens=256).text.strip()
        gen_s = time.perf_counter() - t1
        scored = asr_noise.score(heard, case["expected"])
        row = {
            **{k: v for k, v in case.items() if k not in ("path", "expected")},
            "heard": heard,
            **scored,
            "cer": round(scored["distance"] / max(scored["ref_chars"], 1), 4),
            "asr_s": round(gen_s, 2),
        }
        rows.append(row)
        with open(rows_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        screen.info(f"{row['condition']} {row['i']}: CER={row['cer']:.2%} {heard}")

    cells = {}
    for condition in ["clean"] + [f"{s:g} dB" for s in SNRS]:
        picked = [r for r in rows if r["condition"] == condition]
        assert picked, f"bounds: no rows for {condition}"
        distance = sum(r["distance"] for r in picked)
        chars = sum(r["ref_chars"] for r in picked)
        cells[condition] = {
            "cer": round(distance / chars, 4),
            "distance": distance,
            "ref_chars": chars,
            "measured_snr": sorted(
                {r["measured_snr"] for r in picked if r["measured_snr"] is not None}
            ),
            "sentences": len(picked),
        }
    out = {
        "tts_model": TTS_MODEL,
        "tts_revision": TTS.revision,
        "asr_model": ASR_MODEL,
        "seed": SEED,
        "snrs": SNRS,
        "tts_load_s": round(tts_load_s, 1),
        "asr_load_s": round(asr_load_s, 1),
        "cells": cells,
        "rows": rows,
        "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2),
    }
    path = f"{RESULTS}/asr_synth_noise-{stamp}.out"
    with open(path, "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    screen.event("scored", cells=cells)
    screen.event("wrote", path=path)
    screen.event("end")


if __name__ == "__main__":
    main()
