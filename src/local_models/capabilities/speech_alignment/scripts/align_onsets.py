"""Compare the pinned aligner's sentence boundaries with the recordings' acoustic onsets.

The ground truth so far was the clip boundary: each sentence was synthesized on
its own and joined with 0.6 s of silence, so its start in the file is known. That
truth includes whatever lead-in silence the synthesizer wrote into the clip, so
an error measured against it mixes aligner error with the synthesizer's lead-in.
This pass measures the speech onset and offset from the waveform instead, and
compares the aligner's first and last item for each sentence with them.

Frames follow filmkit's own reading of the recording (10 ms RMS), and the
threshold is relative to the recording's speech median, so that one take's level
does not decide what counts as speech.

Surveyed before writing (2026-12-10): tool-survey "字幕对齐起止点与声学起点对比"
found no installed skill, library skill or CLI for it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import json
import time

import numpy as np
from mlx_audio.audio_io import read as read_wav

from local_models.core.paths import evidence

OUT = evidence("align")
GAP = 0.6
SPEECH_FLOOR_DBFS = -45.0
SPEECH_FRACTION = 0.5

STARTS = {
    "Chinese": [0.6, 5.92, 12.04, 16.08, 20.76],
    "English": [0.6, 6.56, 12.68, 18.88, 24.68],
}
WAVS = {"Chinese": f"{OUT}/zh.wav", "English": f"{OUT}/en.wav"}


def reports() -> list[dict]:
    for line in open(f"{OUT}/align_rescore.out"):
        line = line.strip()
        if line.startswith("{") and '"reports"' in line:
            return json.loads(line)["reports"]
    raise SystemExit("no reports line in align_rescore.out")


def levels(path: str):
    pcm, rate = read_wav(path)
    mono = np.asarray(pcm).reshape(-1).astype(np.float32)
    hop = int(0.01 * rate)
    frames = mono[: len(mono) // hop * hop].reshape(-1, hop)
    rms = np.sqrt((frames**2).mean(axis=1))
    floor = 10 ** (SPEECH_FLOOR_DBFS / 20)
    speech = rms[rms > floor]
    if speech.size == 0:
        raise SystemExit(f"{path}: nothing above {SPEECH_FLOOR_DBFS} dBFS")
    return rms, rate, len(mono) / rate, hop, speech


def main() -> None:
    print(
        json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )
    out = []
    for rep in reports():
        lang, items = rep["language"], rep["all_items"]
        rms, rate, duration, hop, speech = levels(WAVS[lang])
        threshold = float(np.median(speech)) * SPEECH_FRACTION
        step = hop / rate
        starts = STARTS[lang]
        clip_ends = [starts[i + 1] - GAP for i in range(len(starts) - 1)] + [duration - GAP]

        rows = []
        for i, (begin, _end) in enumerate(zip(starts, clip_ends, strict=False)):
            limit = starts[i + 1] - 0.1 if i + 1 < len(starts) else duration
            i0 = int((begin - 0.05) / step)
            above = np.where(rms[i0 : int(limit / step)] > threshold)[0]
            if above.size == 0:
                rows.append({"sentence": i + 1, "voiced": False})
                continue
            onset = (i0 + int(above[0])) * step
            offset = (i0 + int(above[-1]) + 1) * step

            mine = [it for it in items if begin - 0.3 <= it["start"] < limit]
            first, last = mine[0], mine[-1]
            rows.append(
                {
                    "sentence": i + 1,
                    "clip_start_s": round(begin, 2),
                    "onset_s": round(onset, 3),
                    "offset_s": round(offset, 3),
                    "first_unit": first["text"],
                    "aligner_start_s": first["start"],
                    "start_error_ms": round((first["start"] - onset) * 1000),
                    "last_unit": last["text"],
                    "aligner_end_s": last["end"],
                    "end_error_ms": round((last["end"] - offset) * 1000),
                    "grid_frames_start": round(first["start"] / 0.08, 3),
                    "grid_frames_end": round(last["end"] / 0.08, 3),
                }
            )

        live = [r for r in rows if "onset_s" in r]
        st = [abs(r["start_error_ms"]) for r in live]
        en = [abs(r["end_error_ms"]) for r in live]
        out.append(
            {
                "language": lang,
                "threshold": round(threshold, 5),
                "rows": rows,
                "start_mean_ms": round(sum(st) / len(st), 1),
                "start_max_ms": max(st),
                "end_mean_ms": round(sum(en) / len(en), 1),
                "end_max_ms": max(en),
                "all_on_grid": all(
                    abs(r["grid_frames_start"] - round(r["grid_frames_start"])) < 0.02
                    and abs(r["grid_frames_end"] - round(r["grid_frames_end"])) < 0.02
                    for r in live
                ),
            }
        )
    print(json.dumps({"event": "onsets", "languages": out}, ensure_ascii=False), flush=True)
    print(
        json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )


if __name__ == "__main__":
    main()
