"""Score the chunked run against each sentence's acoustic onset, not the clip boundary.

The corpora's clips carry 0.3-0.8 s of leading silence, so a clip-boundary truth counts that
silence as error. This pass measures each sentence's speech onset in the already joined
recording (10 ms RMS frames, threshold at half the speech median, as align_onsets.py does) and
compares it with the chunked alignment and with the whole-file alignment on the same basis.

Waveform reading only; no model is loaded.

Surveyed before writing (2026-12-10): tool-survey "对齐结果按声学起点重新打分" found no
installed skill, library skill or CLI covering it.
"""

from paths import evidence

import glob
import json
import re

import numpy as np
from mlx_audio.audio_io import read as read_wav

OUT = evidence("align") + "/real"
GAP = 0.6
SPEECH_FLOOR_DBFS = -45.0
SPEECH_FRACTION = 0.5
WAVS = {"Chinese": f"{OUT}/real-zh.wav", "English": f"{OUT}/real-en.wav"}


def onsets(path, rows):
    pcm, rate = read_wav(path)
    mono = np.asarray(pcm).reshape(-1).astype(np.float32)
    hop = int(0.01 * rate)
    frames = mono[: len(mono) // hop * hop].reshape(-1, hop)
    rms = np.sqrt((frames**2).mean(axis=1))
    floor = 10 ** (SPEECH_FLOOR_DBFS / 20)
    speech = rms[rms > floor]
    threshold = float(np.median(speech)) * SPEECH_FRACTION
    step = hop / rate
    duration = len(mono) / rate
    starts = [r["truth_s"] for r in rows]
    limit_of = [starts[i + 1] - 0.05 if i + 1 < len(starts) else duration for i in range(len(starts))]
    out = []
    for row, limit in zip(rows, limit_of):
        begin = max(0.0, row["truth_s"] - GAP + 0.02)
        i0 = int(round(begin / step))
        above = np.where(rms[i0 : int(round(limit / step))] > threshold)[0]
        out.append(None if above.size == 0 else round((i0 + int(above[0])) * step, 3))
    return out


def summarize(errs):
    a = sorted(abs(e) for e in errs)
    n = len(a)
    return {
        "n": n,
        "median_ms": round(a[n // 2] * 1000, 1),
        "p90_ms": round(a[int(n * 0.9)] * 1000, 1),
        "max_ms": round(a[-1] * 1000, 1),
        "within_200ms": sum(1 for x in a if x <= 0.2),
        "within_500ms": sum(1 for x in a if x <= 0.5),
        "over_1s": [round(e * 1000) for e in errs if abs(e) > 1.0],
    }


def result_file() -> str:
    """The run's result, not its log: the log is one JSON object per line and shares the prefix."""
    found = sorted(p for p in glob.glob(f"{OUT}/align_chunked-*.out") if re.fullmatch(r"align_chunked-\d{6}\.out", p.rsplit("/", 1)[-1]))
    if not found:
        raise SystemExit("no align_chunked-<HHMMSS>.out result file")
    return found[-1]


def main() -> None:
    source = result_file()
    chunked = json.load(open(source))["reports"]
    whole = json.load(open(f"{OUT}/align_real-090616.out"))["reports"]
    chunked = {r["language"]: r for r in chunked if r["kind"] == "chunked"}
    whole = {r["language"]: r for r in whole}

    report = {}
    for language, path in WAVS.items():
        rows = chunked[language]["per_sentence"]
        on = onsets(path, rows)
        live = [(r, o) for r, o in zip(rows, on) if o is not None and "aligner_s" in r]
        miss = len(rows) - len(live)
        chunk_errs = [r["aligner_s"] - o for r, o in live]
        report[language] = {
            "sentences": len(rows),
            "no_onset": miss,
            "chunked": summarize(chunk_errs),
        }
        # The whole-file alignment, scored against the same onsets and by first-unit text.
        wrows = whole[language]["per_sentence"]
        live2 = [(r, o) for r, o in zip(wrows, on) if o is not None and "aligner_s" in r]
        whole_errs = [r["aligner_s"] - o for r, o in live2]
        report[language]["whole"] = summarize(whole_errs)

        print(json.dumps({"event": "scored", "language": language, **report[language]}), flush=True)

    path = source.replace(".out", "-onsets.out")
    with open(path, "w") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print(json.dumps({"event": "wrote", "path": path}), flush=True)


if __name__ == "__main__":
    main()
