"""Read an asr_noise result and lay the noise cost out as a table.

Reads the saved result only, loads no model. For each model it prints a matrix of character
error rate by noise kind and signal-to-noise ratio, next to the clean baseline on the same
clips, plus what the folding of numerals does to each cell and how many answers came back
empty. The point is to say where recognition breaks, not only that it does.

Surveyed before writing (2026-12-10): tool-survey "评测结果表格式化（噪声×信噪比矩阵）" found no
installed skill, library skill or CLI covering it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import glob
import json

import asr_zh

from local_models.core import screen
from local_models.core.paths import evidence


def loops(text: str) -> bool:
    """True when one short span is repeated three or more times running."""
    t = "".join(c for c in text if c.isalnum())
    for size in range(4, 21):
        for start in range(0, max(1, len(t) - 3 * size)):
            span = t[start : start + size]
            if len(span) == size and span * 3 in t:
                return True
    return False


def result_file() -> str:
    found = sorted(glob.glob(evidence("asr-zh") + "/results/asr_noise-*.out"))
    if not found:
        raise SystemExit("no asr_noise-<HHMMSS>.out result file")
    # The name is a time of day without a date, so the newest by name can be a stale run.
    return max(found, key=os.path.getmtime)


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else result_file()
    with open(path) as fh:
        report = json.load(fh)
    screen.info(" ".join(str(x) for x in ["file", path]))
    screen.info(
        " ".join(
            str(x)
            for x in [
                "clips",
                report["clips"],
                "kinds",
                report["kinds"],
                "snrs",
                report["snrs"],
                "peak_rss_gb",
                report["peak_rss_gb"],
            ]
        )
    )

    for result in report["results"]:
        cells = result["cells"]
        clean = cells["clean"]
        screen.info(
            f"\n== {result['model']}  audio={result['audio_s']}s  gen={result['gen_s']}s  "
            f"rtf={result['rtf']}  load={result['load_s']}s"
        )
        screen.info(
            f"   clean  n={clean['n']:3}  cer={clean['cer']:.4f}  "
            f"folded={clean['cer_folded']:.4f}  empty={clean['empty']}"
        )
        screen.info(
            "   kind    " + "".join(f"{f'{s:g}dB':>11}" for s in report["snrs"]) + "      empty"
        )
        for kind in report["kinds"]:
            row = [f"{cells[f'{kind}@{s:g}']['cer']:>11.4f}" for s in report["snrs"]]
            empties = sum(cells[f"{kind}@{s:g}"]["empty"] for s in report["snrs"])
            screen.info(f"   {kind:7}" + "".join(row) + f"      {empties}")
        screen.info("   folded (numerals folded to digits):")
        for kind in report["kinds"]:
            row = [f"{cells[f'{kind}@{s:g}']['cer_folded']:>11.4f}" for s in report["snrs"]]
            screen.info(f"   {kind:7}" + "".join(row))

        # Does the model transcribe what is under the speech? Length ratio, insertions and loops
        # say so.
        screen.info(
            "   transcription of the masker (heard chars / reference chars, insertions per 100 "
            "ref chars, looping clips):"
        )
        rows = report["rows"][result["model"]]
        for kind in report["kinds"]:
            parts = []
            for snr in report["snrs"]:
                part = [r for r in rows if r["kind"] == kind and r["snr"] == snr]
                ref = sum(r["ref_chars"] for r in part)
                heard = sum(len(asr_zh.normalise(r["heard"])) for r in part)
                ins = sum(
                    asr_zh.edits(asr_zh.normalise(r["heard"]), asr_zh.normalise(r["expected"]))[3]
                    for r in part
                )
                lp = sum(1 for r in part if loops(r["heard"]))
                parts.append(
                    f"{snr:g}dB {heard / max(ref, 1):.2f}x/{ins / max(ref, 1) * 100:.0f}/{lp}"
                )
            screen.info(f"   {kind:7} " + "  ".join(parts))

        # The cost of noise, stated as the first level that doubles the clean rate, and the worst
        # cell.
        for kind in report["kinds"]:
            first = next(
                (s for s in report["snrs"] if cells[f"{kind}@{s:g}"]["cer"] >= 2 * clean["cer"]),
                None,
            )
            worst = max(report["snrs"], key=lambda s: cells[f"{kind}@{s:g}"]["cer"])
            screen.info(
                f"   {kind:7} doubles clean at: "
                f"{(f'{first:g} dB' if first is not None else 'never in range')}; worst {worst:g} "
                f"dB -> {cells[f'{kind}@{worst:g}']['cer']:.4f}"
            )


if __name__ == "__main__":
    main()
