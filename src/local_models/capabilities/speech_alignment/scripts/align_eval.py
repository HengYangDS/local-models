"""Measure the pinned forced aligner's boundary accuracy against a known ground truth.

The truth is built, not borrowed: each sentence is synthesized on its own and the
clips are concatenated with a fixed silence between them, so the exact start of
every sentence in the joined recording is known before the aligner runs.

Surveyed before writing (2026-12-10): no installed skill, library skill or CLI
covers aligner accuracy; mflux/mlx-audio ship the model but no scoring harness.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import json
import resource
import time
import unicodedata

import numpy as np
from mlx_audio.audio_io import write as write_wav
from mlx_audio.stt.utils import load_model as load_asr
from mlx_audio.tts.utils import load_model as load_tts

from local_models.core import screen
from local_models.core.paths import evidence, tool_cache

VOICE = tool_cache("narration-voice")
ALIGNER = tool_cache("narration-aligner")
OUT = evidence("align")
GAP = 0.6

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


def kept(ch: str) -> bool:
    return ch == "'" or unicodedata.category(ch)[0] in ("L", "N")


def units(text: str) -> list[str]:
    """The units the aligner is expected to emit: one per CJK character, one per Latin word."""
    out, latin = [], []
    for ch in text:
        if "一" <= ch <= "鿿":
            if latin:
                out.extend(w for w in "".join(latin).split() if w)
                latin = []
            out.append(ch)
        elif kept(ch):
            latin.append(ch)
        elif latin:
            out.extend(w for w in "".join(latin).split() if w)
            latin = []
    if latin:
        out.extend(w for w in "".join(latin).split() if w)
    return out


def peak_gb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2)


def transcript(sentences: list[str], lang_code: str) -> str:
    """The text the aligner reads: Chinese runs together, English keeps a space between it."""
    return "".join(sentences) if lang_code == "zh" else " ".join(sentences)


def synth(voice, sentences, lang_code, path):
    clips, starts, cursor = [], [], 0.0
    sr = None
    for text in sentences:
        chunks = list(voice.generate(text=text, lang_code=lang_code, verbose=False))
        audio = np.concatenate([np.array(c.audio).reshape(-1) for c in chunks])
        sr = chunks[0].sample_rate
        clips.append(np.zeros(int(GAP * sr), dtype=audio.dtype))
        cursor += GAP
        starts.append(cursor)
        clips.append(audio)
        cursor += len(audio) / sr
    clips.append(np.zeros(int(GAP * sr), dtype=clips[-1].dtype))
    joined = np.concatenate(clips)
    write_wav(path, joined, sr)
    return path, starts, len(joined) / sr, transcript(sentences, lang_code)


def score(aligner, path, text, starts, duration, lang, sentences):
    t0 = time.perf_counter()
    result = aligner.generate(audio=path, text=text, language=lang)
    elapsed = time.perf_counter() - t0
    items = list(result.items)
    expected = sum(len(units(s)) for s in sentences)
    if not sentences or not expected or len(starts) != len(sentences) or len(items) != expected:
        raise RuntimeError(
            f"bounds: sentences={len(sentences)} starts={len(starts)} "
            f"units={len(items)} expected={expected}"
        )

    per_sentence, at = [], 0
    for sentence, truth in zip(sentences, starts, strict=False):
        n = len(units(sentence))
        last = items[at + n - 1]
        pred = items[at].start_time
        per_sentence.append(
            {
                "first_unit": items[at].text,
                "units": n,
                "truth_s": round(truth, 3),
                "aligner_s": round(pred, 3),
                "error_ms": round((pred - truth) * 1000),
                "last_unit": last.text,
                "aligner_end_s": round(last.end_time, 3),
            }
        )
        at += n
    errs = [abs(r["error_ms"]) for r in per_sentence]
    return {
        "language": lang,
        "duration_s": round(duration, 2),
        "align_s": round(elapsed, 2),
        "rtf": round(elapsed / duration, 3),
        "items": len(items),
        "units_expected": expected,
        "peak_rss_gb": peak_gb(),
        "per_sentence": per_sentence,
        "mean_abs_error_ms": round(sum(errs) / len(errs), 1) if errs else None,
        "max_abs_error_ms": max(errs) if errs else None,
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    screen.event("start", sentences=len(ZH) + len(EN), units=sum(len(units(s)) for s in ZH + EN))
    t0 = time.perf_counter()
    voice = load_tts(VOICE)
    screen.event("voice_loaded", seconds=round(time.perf_counter() - t0, 1))

    zh_path, zh_starts, zh_dur, zh_text = synth(voice, ZH, "zh", f"{OUT}/zh.wav")
    en_path, en_starts, en_dur, en_text = synth(voice, EN, "en", f"{OUT}/en.wav")
    screen.event("synthesized", zh_s=round(zh_dur, 2), en_s=round(en_dur, 2))

    t0 = time.perf_counter()
    aligner = load_asr(ALIGNER)
    screen.event("aligner_loaded", seconds=round(time.perf_counter() - t0, 1))

    reports = [
        score(aligner, zh_path, zh_text, zh_starts, zh_dur, "Chinese", ZH),
        score(aligner, en_path, en_text, en_starts, en_dur, "English", EN),
    ]
    screen.event("reports", reports=reports)
    out = f"{OUT}/align_synthetic-{time.strftime('%H%M%S', time.gmtime())}.out"
    with open(out, "w") as fh:
        json.dump({"reports": reports, "peak_rss_gb": peak_gb()}, fh, ensure_ascii=False, indent=1)
    screen.event("wrote", path=out)
    screen.event("end")


if __name__ == "__main__":
    main()
