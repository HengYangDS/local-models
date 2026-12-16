"""Test whether the aligner's tail collapse on long real recordings is a length problem.

align_real-090616.out aligned 346 s of joined AISHELL speech and 305 s of joined
LibriSpeech speech in one call each. Item counts matched the text exactly, but from about
279 s (Chinese) and 252 s (English) every sentence's first unit came back at the same
timestamp (277.44 s and 252.32 s), so everything after that point was compressed onto one
instant. This run separates two explanations:

1. Chunking. Split the same joined recording at sentence boundaries into chunks of
   CHUNK_SENTENCES sentences, align each chunk on its own, add the chunk's offset back,
   and score exactly as before. If chunking removes the collapse, the fault is a function
   of input length and a caller can avoid it by cutting the recording.
2. Length. Align the first N seconds of the same recording, with only the text of the
   sentences that lie inside N, for each N in PREFIX_SECONDS. This finds the length at
   which the tail stops tracking.

Both use the sentence starts of align_real.py, which builds the joined recording from
known clips, so the ground truth does not depend on the aligner.

Run through the host ticket: it loads the aligner.

Surveyed before writing (2026-12-10): tool-survey "长录音按句界切块再拼接时间轴的强制对齐复测"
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

# The run uses `python -I`, which leaves the script's directory off sys.path.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import align_real as ar

ALIGNER = tool_cache("narration-aligner")
OUT = evidence("align") + "/real"
GAP = 0.6
CHUNK_SENTENCES = 10
PREFIX_SECONDS = {
    "Chinese": [60, 120, 180, 240, 280, 320, 346],
    "English": [60, 120, 180, 240, 280, 305],
}


def joined(clips):
    """The recording's PCM, its sample rate and each sentence's start, as align_real joins it."""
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


def items_of(result):
    return [
        {"text": i.text, "start": round(i.start_time, 3), "end": round(i.end_time, 3)}
        for i in result.items
    ]


def repeated_runs(pairs):
    """Consecutive sentences whose aligned start is identical."""
    runs = []
    for row in pairs:
        start = row.get("aligner_s")
        if runs and runs[-1][0].get("aligner_s") == start:
            runs[-1].append(row)
        else:
            runs.append([row])
    return [g for g in runs if len(g) > 1]


def run_chunked(aligner, pcm, rate, sentences, starts, language):
    text_of = (lambda s: "".join(s)) if language == "Chinese" else (lambda s: " ".join(s))
    whole = len(pcm) / rate
    items = []
    for first in range(0, len(sentences), CHUNK_SENTENCES):
        last = min(first + CHUNK_SENTENCES, len(sentences))
        begin = max(0.0, starts[first] - GAP)
        end = starts[last] if last < len(sentences) else whole
        clip = pcm[int(round(begin * rate)) : int(round(end * rate))]
        result = aligner.generate(
            audio=clip, text=text_of(sentences[first:last]), language=language
        )
        for item in items_of(result):
            items.append(
                {
                    "text": item["text"],
                    "start": round(item["start"] + begin, 3),
                    "end": round(item["end"] + begin, 3),
                }
            )
        print(
            json.dumps(
                {
                    "event": "chunk",
                    "language": language,
                    "first": first,
                    "last": last,
                    "seconds": round(end - begin, 1),
                    "items": len(result.items),
                }
            ),
            flush=True,
        )
    report = ar.score(items, sentences, starts)
    report.update(
        {
            "chunks": (len(sentences) + CHUNK_SENTENCES - 1) // CHUNK_SENTENCES,
            "items": len(items),
            "repeated": [
                [{"truth_s": r.get("truth_s"), "aligner_s": r.get("aligner_s")} for r in g]
                for g in repeated_runs(report["per_sentence"])
            ],
        }
    )
    return report


def run_prefix(aligner, pcm, rate, sentences, starts, language, seconds):
    text_of = (lambda s: "".join(s)) if language == "Chinese" else (lambda s: " ".join(s))
    inside = [i for i, s in enumerate(starts) if s + 1.0 < seconds]
    if not inside:
        return {"seconds": seconds, "sentences": 0}
    last = inside[-1]
    end = min(len(pcm) / rate, starts[last + 1] if last + 1 < len(sentences) else len(pcm) / rate)
    clip = pcm[: int(round(end * rate))]
    result = aligner.generate(audio=clip, text=text_of(sentences[: last + 1]), language=language)
    items = items_of(result)
    report = ar.score(items, sentences[: last + 1], starts[: last + 1])
    tail = report["per_sentence"][-1]
    return {
        "seconds": round(end, 1),
        "sentences": last + 1,
        "items": len(items),
        "units_expected": sum(len(ar.units(s)) for s in sentences[: last + 1]),
        "matched": report["matched"],
        "mean_abs_error_ms": report["mean_abs_error_ms"],
        "max_abs_error_ms": report["max_abs_error_ms"],
        "last_truth_s": tail.get("truth_s"),
        "last_aligner_s": tail.get("aligner_s"),
        "last_error_ms": tail.get("error_ms"),
        "repeated_groups": len(repeated_runs(report["per_sentence"])),
    }


def main() -> None:
    print(
        json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )
    t0 = time.perf_counter()
    aligner = load_model(ALIGNER)
    print(
        json.dumps({"event": "loaded", "seconds": round(time.perf_counter() - t0, 1)}), flush=True
    )

    reports = []
    for language, clips in (("Chinese", ar.aishell()), ("English", ar.librispeech())):
        pcm, rate, starts = joined(clips)
        sentences = [text for _, text in clips]
        print(
            json.dumps(
                {
                    "event": "recording",
                    "language": language,
                    "seconds": round(len(pcm) / rate, 1),
                    "sentences": len(sentences),
                }
            ),
            flush=True,
        )

        t0 = time.perf_counter()
        chunked = run_chunked(aligner, pcm, rate, sentences, starts, language)
        chunked["align_s"] = round(time.perf_counter() - t0, 2)
        chunked["language"] = language
        reports.append({"kind": "chunked", **chunked})
        print(
            json.dumps(
                {
                    "event": "chunked",
                    "language": language,
                    "mean_ms": chunked["mean_abs_error_ms"],
                    "max_ms": chunked["max_abs_error_ms"],
                    "matched": chunked["matched"],
                    "repeated_groups": len(chunked["repeated"]),
                    "align_s": chunked["align_s"],
                }
            ),
            flush=True,
        )

        sweep = []
        for seconds in PREFIX_SECONDS[language]:
            row = run_prefix(aligner, pcm, rate, sentences, starts, language, seconds)
            sweep.append(row)
            print(json.dumps({"event": "prefix", "language": language, **row}), flush=True)
        reports.append({"kind": "prefix", "language": language, "rows": sweep})

    out = f"{OUT}/align_chunked-{time.strftime('%H%M%S', time.gmtime())}.out"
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
