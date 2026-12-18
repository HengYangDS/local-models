"""Align real human speech: AISHELL-1 Mandarin and LibriSpeech English.

Every number so far was measured on audio the local TTS made, so it says nothing
about how the aligner behaves on a human voice. This run uses two public corpora
with human transcripts: AISHELL-1 (one speaker, read Mandarin) and the 73-clip
LibriSpeech dummy set.

The ground truth is still built rather than borrowed: each clip is joined into
one recording with a known gap, so every sentence's start in the file is known
before the aligner runs. The transcripts come with the corpora; Qwen3-ASR also
reads the same recording, so a text mismatch can be told apart from an
alignment error.

Run through the host ticket: it loads the aligner and the recogniser.

Surveyed before writing (2026-12-10): tool-survey "真实录音的字幕强制对齐精度测试"
found no installed skill, library skill or CLI covering it.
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
from mlx_audio.audio_io import read as read_wav
from mlx_audio.audio_io import write as write_wav
from mlx_audio.stt.utils import load_model

from local_models.core.paths import evidence, tool_cache

ALIGNER = tool_cache("narration-aligner")
OUT = evidence("align") + "/real"
GAP = 0.6
MAX_CLIPS = {"Chinese": 60, "English": 40}


def norm(text: str) -> str:
    return "".join(ch for ch in text.lower() if unicodedata.category(ch)[0] in ("L", "N"))


def units(text: str) -> list[str]:
    """One unit per CJK character, one per run of Latin letters and digits."""
    out, latin = [], []
    for ch in text:
        if "一" <= ch <= "鿿":
            latin_text = "".join(latin).strip()
            out.extend(w for w in latin_text.split() if w) if latin_text else None
            latin = []
            out.append(ch)
        elif ch.isalnum() or ch == "'":
            latin.append(ch)
        else:
            latin_text = "".join(latin).strip()
            out.extend(w for w in latin_text.split() if w)
            latin = []
    latin_text = "".join(latin).strip()
    out.extend(w for w in latin_text.split() if w)
    return out


def first_unit(sentence: str) -> str:
    for ch in sentence:
        if ch.isalnum():
            return norm(ch if "一" <= ch <= "鿿" else sentence.split()[0])
    return ""


def aishell() -> list[tuple[str, str]]:
    root = f"{OUT}/aishell/train/S0002"
    lines = {}
    for line in open(f"{OUT}/aishell_transcript_v0.8.txt"):
        parts = line.split()
        if len(parts) > 1:
            lines[parts[0]] = "".join(parts[1:])
    clips = sorted(name[:-4] for name in os.listdir(root) if name.endswith(".wav"))
    return [(f"{root}/{clip}.wav", lines[clip]) for clip in clips if clip in lines][
        : MAX_CLIPS["Chinese"]
    ]


def librispeech() -> list[tuple[str, str]]:
    with open(f"{OUT}/manifest.json") as fh:
        man = json.load(fh)
    # The manifest's path records the old host location; the clips sit beside the manifest.
    clips = [(os.path.join(OUT, os.path.basename(m["path"])), m["text"]) for m in man]
    return clips[: MAX_CLIPS["English"]]


def join(clips: list[tuple[str, str]], path: str):
    parts, starts, cursor, rate = [], [], 0.0, 16000
    for audio_path, _ in clips:
        pcm, rate = read_wav(audio_path)
        audio = np.asarray(pcm).reshape(-1).astype(np.float32)
        parts.append(np.zeros(int(GAP * rate), dtype=np.float32))
        cursor += GAP
        starts.append(round(cursor, 3))
        parts.append(audio)
        cursor += len(audio) / rate
    parts.append(np.zeros(int(GAP * rate), dtype=np.float32))
    write_wav(path, np.concatenate(parts), rate)
    return starts, cursor + GAP


def score(items: list[dict], sentences: list[str], starts: list[float]):
    found, at = [], 0
    for sentence, truth in zip(sentences, starts, strict=False):
        target = first_unit(sentence)
        hit = next((k for k in range(at, len(items)) if norm(items[k]["text"]) == target), None)
        if hit is None:
            found.append({"sentence": sentence[:12], "matched": False})
            continue
        at = hit + 1
        found.append(
            {
                "sentence": sentence[:12],
                "first_unit": items[hit]["text"],
                "truth_s": truth,
                "aligner_s": items[hit]["start"],
                "error_ms": round((items[hit]["start"] - truth) * 1000),
            }
        )
    errs = [abs(r["error_ms"]) for r in found if "error_ms" in r]
    return {
        "per_sentence": found,
        "matched": len(errs),
        "sentences": len(sentences),
        "mean_abs_error_ms": round(sum(errs) / len(errs), 1) if errs else None,
        "max_abs_error_ms": max(errs) if errs else None,
    }


def edit_distance(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def main() -> None:
    print(
        json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )
    t0 = time.perf_counter()
    aligner = load_model(ALIGNER)
    asr = load_model(tool_cache("narration-recognizer"))
    print(
        json.dumps({"event": "loaded", "seconds": round(time.perf_counter() - t0, 1)}), flush=True
    )

    reports = []
    for language, clips in (("Chinese", aishell()), ("English", librispeech())):
        key = "zh" if language == "Chinese" else "en"
        path = f"{OUT}/real-{key}.wav"
        starts, duration = join(clips, path)
        sentences = [text for _, text in clips]
        text = "".join(sentences) if language == "Chinese" else " ".join(sentences)

        t0 = time.perf_counter()
        result = aligner.generate(audio=path, text=text, language=language)
        align_s = time.perf_counter() - t0
        items = [
            {"text": i.text, "start": round(i.start_time, 3), "end": round(i.end_time, 3)}
            for i in result.items
        ]

        t0 = time.perf_counter()
        heard = asr.generate(str(path), language=language)
        heard_text = heard.text

        report = score(items, sentences, starts)
        reference = norm(text)
        report.update(
            {
                "language": language,
                "clips": len(clips),
                "duration_s": round(duration, 1),
                "path": path,
                "align_s": round(align_s, 2),
                "items": len(items),
                "units_expected": sum(len(units(s)) for s in sentences),
                "asr_s": round(time.perf_counter() - t0, 2),
                "asr_cer": round(
                    edit_distance(norm(heard_text), reference) / max(len(reference), 1), 4
                ),
                "asr_head": heard_text[:120],
            }
        )
        reports.append(report)
        print(
            json.dumps(
                {
                    "event": "language",
                    "language": language,
                    "clips": len(clips),
                    "duration_s": report["duration_s"],
                    "items": report["items"],
                    "units_expected": report["units_expected"],
                    "matched": report["matched"],
                    "mean_ms": report["mean_abs_error_ms"],
                    "max_ms": report["max_abs_error_ms"],
                    "asr_cer": report["asr_cer"],
                    "align_s": report["align_s"],
                },
                ensure_ascii=False,
            ),
            flush=True,
        )

    out = f"{OUT}/align_real-{time.strftime('%H%M%S', time.gmtime())}.out"
    with open(out, "w") as fh:
        json.dump(
            {
                "reports": reports,
                "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2),
            },
            fh,
            ensure_ascii=False,
            indent=1,
        )
    print(json.dumps({"event": "wrote", "path": out}), flush=True)
    print(
        json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )


if __name__ == "__main__":
    main()
