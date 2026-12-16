"""Score real-speech alignment word by word, against each sentence's acoustic onset.

The earlier real-speech runs matched each sentence's first unit by text while walking forward
through the aligner's items. That walk is wrong whenever a sentence starts with a unit the
text already used ("四", "THE", "KALIKO"): it lands on the earlier occurrence and reports a
false offset of seconds. The item count equals the number of written units exactly, for both
languages, so the honest comparison is positional: item k against unit k of the joined text.

This run aligns the same joined recordings twice, whole and in chunks of CHUNK sentences, saves
every item, and scores both against the speech onset measured from the waveform. It also
reports how many items read as their expected unit, which is what makes the positional
comparison valid.

Run through the host ticket: it loads the aligner.

Surveyed before writing (2026-12-10): tool-survey "对齐结果按位置逐词配对并对照声学起点打分"
found no installed skill, library skill or CLI covering it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import json
import os
import resource
import sys
import time

import numpy as np
from mlx_audio.audio_io import read as read_wav
from mlx_audio.stt.utils import load_model

from local_models.core.paths import evidence, tool_cache

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import align_real as ar

ALIGNER = tool_cache("narration-aligner")
OUT = evidence("align") + "/real"
GAP = 0.6
CHUNK = 10
SPEECH_FLOOR_DBFS = -45.0
SPEECH_FRACTION = 0.5


def joined(clips):
    parts, starts, cursor, rate = [], [], 0.0, 16000
    for path, _ in clips:
        pcm, rate = read_wav(path)
        audio = np.asarray(pcm).reshape(-1).astype(np.float32)
        parts.append(np.zeros(int(GAP * rate), dtype=np.float32))
        cursor += GAP
        starts.append(round(cursor, 3))
        parts.append(audio)
        cursor += len(audio) / rate
    parts.append(np.zeros(int(GAP * rate), dtype=np.float32))
    return np.concatenate(parts), rate, starts


def speech_onsets(pcm, rate, starts):
    """Each sentence's first voiced 10 ms frame, from the clip start to the next clip's start."""
    hop = int(0.01 * rate)
    frames = pcm[: len(pcm) // hop * hop].reshape(-1, hop)
    rms = np.sqrt((frames**2).mean(axis=1))
    speech = rms[rms > 10 ** (SPEECH_FLOOR_DBFS / 20)]
    threshold = float(np.median(speech)) * SPEECH_FRACTION
    step = hop / rate
    out = []
    for i, begin in enumerate(starts):
        limit = starts[i + 1] - 0.05 if i + 1 < len(starts) else len(pcm) / rate
        first = int(round(max(0.0, begin - GAP + 0.02) / step))
        above = np.where(rms[first : int(round(limit / step))] > threshold)[0]
        out.append(None if above.size == 0 else round((first + int(above[0])) * step, 3))
    return out


def align(aligner, audio, text, language):
    result = aligner.generate(audio=audio, text=text, language=language)
    return [
        {"text": i.text, "start": round(i.start_time, 3), "end": round(i.end_time, 3)}
        for i in result.items
    ]


def align_chunks(aligner, pcm, rate, sentences, starts, language):
    text_of = (lambda s: "".join(s)) if language == "Chinese" else (lambda s: " ".join(s))
    whole = len(pcm) / rate
    items = []
    for first in range(0, len(sentences), CHUNK):
        last = min(first + CHUNK, len(sentences))
        begin = max(0.0, starts[first] - GAP)
        end = starts[last] if last < len(sentences) else whole
        clip = pcm[int(round(begin * rate)) : int(round(end * rate))]
        for item in align(aligner, clip, text_of(sentences[first:last]), language):
            items.append(
                {
                    "text": item["text"],
                    "start": round(item["start"] + begin, 3),
                    "end": round(item["end"] + begin, 3),
                }
            )
    return items


def score(items, sentences, starts, onsets, language):
    """Item k against unit k, and each sentence's first item against its onset."""
    expected, owner = [], []
    for index, sentence in enumerate(sentences):
        for unit in ar.units(sentence):
            expected.append(unit)
            owner.append(index)

    mismatched = [
        k
        for k, item in enumerate(items[: len(expected)])
        if ar.norm(item["text"]) != ar.norm(expected[k])
    ]

    first_item = {}
    for k, sentence_index in enumerate(owner[: len(items)]):
        first_item.setdefault(sentence_index, k)

    rows = []
    for index, begin in enumerate(starts):
        row = {"sentence": sentences[index][:12], "clip_start_s": begin}
        onset = onsets[index]
        if onset is not None:
            row["onset_s"] = onset
        if index not in first_item:
            row["missing"] = True
            rows.append(row)
            continue
        k = first_item[index]
        start = items[k]["start"]
        row["aligner_s"] = start
        row["error_vs_clip_ms"] = round((start - begin) * 1000)
        if onset is not None:
            row["error_vs_onset_ms"] = round((start - onset) * 1000)
        rows.append(row)

    def summary(key):
        values = sorted(abs(r[key]) for r in rows if key in r)
        n = len(values)
        if not n:
            return {}
        return {
            "n": n,
            "median_ms": round(values[n // 2]),
            "p90_ms": round(values[min(n - 1, int(n * 0.9))]),
            "max_ms": round(values[-1]),
            "within_200ms": sum(1 for v in values if v <= 200),
            "within_500ms": sum(1 for v in values if v <= 500),
            "over_1s": sum(1 for v in values if v > 1000),
        }

    return {
        "sentences": len(sentences),
        "units_expected": len(expected),
        "items": len(items),
        "items_reading_as_expected": len(expected) - len(mismatched),
        "mismatched_positions": mismatched[:20],
        "vs_clip": summary("error_vs_clip_ms"),
        "vs_onset": summary("error_vs_onset_ms"),
        "rows": rows,
    }


def main() -> None:
    print(
        json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )
    aligner = load_model(ALIGNER)
    print(json.dumps({"event": "loaded"}), flush=True)
    reports = []
    for language, clips in (("Chinese", ar.aishell()), ("English", ar.librispeech())):
        pcm, rate, starts = joined(clips)
        sentences = [text for _, text in clips]
        text = "".join(sentences) if language == "Chinese" else " ".join(sentences)
        onsets = speech_onsets(pcm, rate, starts)

        t0 = time.perf_counter()
        whole_items = align(aligner, pcm, text, language)
        whole_s = round(time.perf_counter() - t0, 2)

        t0 = time.perf_counter()
        chunk_items = align_chunks(aligner, pcm, rate, sentences, starts, language)
        chunk_s = round(time.perf_counter() - t0, 2)

        for kind, items, seconds in (
            ("whole", whole_items, whole_s),
            ("chunked", chunk_items, chunk_s),
        ):
            report = score(items, sentences, starts, onsets, language)
            report.update(
                {
                    "language": language,
                    "kind": kind,
                    "align_s": seconds,
                    "seconds_of_audio": round(len(pcm) / rate, 1),
                }
            )
            reports.append(report)
            print(
                json.dumps(
                    {
                        "event": "scored",
                        "language": language,
                        "kind": kind,
                        "items": report["items"],
                        "units": report["units_expected"],
                        "read_as_expected": report["items_reading_as_expected"],
                        "vs_clip": report["vs_clip"],
                        "vs_onset": report["vs_onset"],
                        "align_s": seconds,
                    }
                ),
                flush=True,
            )

    out = f"{OUT}/align_real2-{time.strftime('%H%M%S', time.gmtime())}.out"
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
