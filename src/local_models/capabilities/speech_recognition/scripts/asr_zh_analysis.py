"""Read an asr_zh result and show where the Chinese recognition errors are.

Reads the saved result only, loads no model. Per corpus and per model it prints the character
error rate, the split between substitutions, deletions and insertions, and the worst clips, so
the report can say whether a model mis-hears characters, drops the end of a sentence, or adds
words that were never spoken.

Surveyed before writing (2026-12-10): tool-survey "中文语音识别字错率评测（FLEURS 中文、逐句 CER）"
found no installed skill, library skill or CLI covering it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import glob
import json
import re

from local_models.core import screen
from local_models.core.paths import evidence

# A reference with digits or Latin letters is where those conversions land: "15" read as
# "十五", "2011" read as "二零一一", "Scotturb" read as "斯科特". Their CER says more about
# how the model writes numbers than about whether it heard the words.
DIGITS_OR_LATIN = re.compile(r"[0-9A-Za-z]")


def result_file() -> str:
    found = sorted(glob.glob(evidence("asr-zh") + "/results/asr_zh-*.out"))
    if not found:
        raise SystemExit("no asr_zh-<HHMMSS>.out result file")
    return found[-1]


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else result_file()
    with open(path) as fh:
        report = json.load(fh)
    screen.info(" ".join(str(x) for x in ["file", path]))
    screen.info(
        " ".join(
            str(x)
            for x in [
                "cases",
                report["cases"],
                "corpora",
                report["corpora"],
                "peak_rss_gb",
                report["peak_rss_gb"],
            ]
        )
    )

    for result in report["results"]:
        screen.info(
            f"\n== {result['model']}  n={result['n']}  audio={result['audio_s']}s  "
            f"cer={result['cer']}  subs={result['subs']} dels={result['dels']} "
            f"ins={result['ins']}  empty={result['empty_answers']}  rtf={result['rtf']}  "
            f"load={result['load_s']}s  peak={result['mlx_peak_gb']}GB"
        )
        for corpus, part in result["by_corpus"].items():
            genders = "  ".join(f"{g}={v['cer']}(n={v['n']})" for g, v in part["by_gender"].items())
            screen.info(f"   {corpus:8} n={part['n']:4}  cer={part['cer']:.4f}   {genders}")
        rows = report["rows"][result["model"]]
        worst = sorted(rows, key=lambda r: -r["cer"])[:6]
        for row in worst:
            screen.info(f"   cer {row['cer']:.2f}  want {row['expected'][:34]!r}")
            screen.info(f"              heard {row['heard'][:40]!r}")
        clean = sum(1 for r in rows if r["distance"] == 0)
        screen.info(f"   exact clips {clean}/{len(rows)} = {clean / len(rows):.3f}")
        plain = [r for r in rows if not DIGITS_OR_LATIN.search(r["expected"])]
        if plain:
            chars = sum(r["ref_chars"] for r in plain)
            hits = sum(r["distance"] for r in plain)
            screen.info(f"   without digits/latin: n={len(plain)} cer={hits / max(chars, 1):.4f}")
        # Error by sentence length, so a long-sentence weakness is not hidden in the average.
        buckets = [(0, 15), (15, 25), (25, 40), (40, 10_000)]
        for low, high in buckets:
            part = [r for r in rows if low <= r["ref_chars"] < high]
            if not part:
                continue
            chars = sum(r["ref_chars"] for r in part)
            screen.info(
                f"   {low:2}-{(high if high < 10000 else '+'):>3} chars: n={len(part):4} "
                f"cer={sum(r['distance'] for r in part) / max(chars, 1):.4f}"
            )


if __name__ == "__main__":
    main()
