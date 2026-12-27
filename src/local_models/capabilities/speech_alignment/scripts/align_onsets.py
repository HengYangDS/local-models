"""Compare the pinned aligner's sentence boundaries with the recordings' acoustic onsets.

The synthetic evaluation writes each sentence on its own and joins the clips with 0.6 s of
silence, so the clip starts are known; the waveform shows where speech actually begins and ends
inside each clip, including the synthesizer's lead-in and tail. This pass measures those
acoustic boundaries from the newest synthetic run's speech and compares the aligner's first and
last unit of each sentence with them.

Frames follow filmkit's own reading of the recording (10 ms RMS), and the threshold is relative
to the recording's speech median, so that one take's level does not decide what counts as speech.

Surveyed before writing (2026-12-10): tool-survey "字幕对齐起止点与声学起点对比"
found no installed skill, library skill or CLI for it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import glob
import json
import statistics

import numpy as np
from mlx_audio.audio_io import read as read_wav

from local_models.core import screen
from local_models.core.paths import evidence

OUT = evidence("align")
SPEECH_FLOOR_DBFS = -45.0
SPEECH_FRACTION = 0.5
WAVS = {"Chinese": f"{OUT}/zh.wav", "English": f"{OUT}/en.wav"}


def report_file() -> str:
    """The newest synthetic run's report, which the same run's zh.wav and en.wav sit beside.

    An older ticket log under the same name is not a report and is skipped.
    """
    found = sorted(glob.glob(f"{OUT}/align_synthetic-*.out"), key=os.path.getmtime, reverse=True)
    for path in found:
        try:
            with open(path) as fh:
                text = fh.read()
        except OSError:
            continue
        try:
            report = json.loads(text)
        except json.JSONDecodeError:
            continue
        if isinstance(report, dict) and "reports" in report:
            return path
    raise SystemExit(f"no align_synthetic-<HHMMSS>.out report in {OUT}")


def levels(path: str) -> tuple[list[float], float, float, list[float]]:
    """10 ms RMS frames of one recording, the frame step, its length and the speech frames."""
    pcm, rate = read_wav(path)
    mono = np.asarray(pcm).reshape(-1).astype(np.float32)
    hop = int(0.01 * rate)
    frames = mono[: len(mono) // hop * hop].reshape(-1, hop)
    rms = np.sqrt((frames**2).mean(axis=1))
    floor = 10 ** (SPEECH_FLOOR_DBFS / 20)
    speech = rms[rms > floor]
    if speech.size == 0:
        raise SystemExit(f"{path}: nothing above {SPEECH_FLOOR_DBFS} dBFS")
    return [float(v) for v in rms], hop / rate, len(mono) / rate, [float(v) for v in speech]


def bounds(
    rms: list[float], threshold: float, begin: float, limit: float, step: float
) -> tuple[float, float] | None:
    """The acoustic onset and offset of the speech inside one sentence's span."""
    i0 = int((begin - 0.05) / step)
    hits = [i for i in range(i0, min(int(limit / step), len(rms))) if rms[i] > threshold]
    if not hits:
        return None
    return hits[0] * step, (hits[-1] + 1) * step


def score(report: dict, rms: list[float], step: float, duration: float, threshold: float) -> dict:
    """Align the aligner's first and last unit of each sentence against the waveform."""
    sentences = report["per_sentence"]
    if not sentences:
        raise RuntimeError(f"bounds: no sentences in {report['language']}")
    rows = []
    for i, sentence in enumerate(sentences):
        begin = sentence["truth_s"]
        limit = sentences[i + 1]["truth_s"] - 0.1 if i + 1 < len(sentences) else duration
        found = bounds(rms, threshold, begin, limit, step)
        if found is None:
            rows.append({"sentence": i + 1, "voiced": False})
            continue
        onset, offset = found
        rows.append(
            {
                "sentence": i + 1,
                "clip_start_s": round(begin, 2),
                "onset_s": round(onset, 3),
                "offset_s": round(offset, 3),
                "first_unit": sentence["first_unit"],
                "aligner_start_s": sentence["aligner_s"],
                "start_error_ms": round((sentence["aligner_s"] - onset) * 1000),
                "last_unit": sentence["last_unit"],
                "aligner_end_s": sentence["aligner_end_s"],
                "end_error_ms": round((sentence["aligner_end_s"] - offset) * 1000),
            }
        )
    live = [r for r in rows if "onset_s" in r]
    if not live:
        raise RuntimeError(f"bounds: no voiced sentence in {report['language']}")
    st = [abs(r["start_error_ms"]) for r in live]
    en = [abs(r["end_error_ms"]) for r in live]
    return {
        "language": report["language"],
        "threshold": round(threshold, 5),
        "rows": rows,
        "start_mean_ms": round(sum(st) / len(st), 1),
        "start_max_ms": max(st),
        "end_mean_ms": round(sum(en) / len(en), 1),
        "end_max_ms": max(en),
    }


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else report_file()
    with open(path) as fh:
        reports = json.load(fh)["reports"]
    screen.event(
        "start",
        report=path,
        languages=len(reports),
        sentences=sum(len(r["per_sentence"]) for r in reports),
    )
    out = []
    for report in reports:
        rms, step, duration, speech = levels(WAVS[report["language"]])
        threshold = statistics.median(speech) * SPEECH_FRACTION
        out.append(score(report, rms, step, duration, threshold))
    screen.event("onsets", languages=out)
    screen.event("end")


if __name__ == "__main__":
    main()
