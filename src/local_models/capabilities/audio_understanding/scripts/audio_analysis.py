"""Read an audio_understanding result and show where its mistakes cluster.

Reads the saved result only, loads no model. It prints the per-category accuracy of the
closed-set sound task, the most frequent confusions, the emotion matrix, and the worst speech
clips, so the report states which sounds and which emotions the model misses rather than only
one overall figure.

Surveyed before writing (2026-12-10): tool-survey "评测结果混淆矩阵与错误归类" found no
installed skill, library skill or CLI covering it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import collections
import glob
import json
import re

from local_models.core import screen
from local_models.core.paths import evidence


def result_file() -> str:
    found = sorted(
        path
        for path in glob.glob(evidence("audio") + "/audio_understanding-*.out")
        if re.fullmatch(r"audio_understanding-\d{6}\.out", path.rsplit("/", 1)[-1])
    )
    if not found:
        raise SystemExit("no audio_understanding-<HHMMSS>.out result file")
    # The name is a time of day without a date, so the newest by name can be a stale run.
    return max(found, key=os.path.getmtime)


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else result_file()
    with open(path) as fh:
        report = json.load(fh)
    screen.info(" ".join(str(x) for x in ["file", path]))
    screen.info(" ".join(str(x) for x in ["peak_rss_gb", report["peak_rss_gb"]]))

    sound = report["sound"]
    screen.info(
        f"\n== sound  n={sound['n']} closed={sound['closed_accuracy']} "
        f"open_recall={sound['open_recall']} unparsed={sound['unparsed']}"
    )
    per = collections.defaultdict(lambda: [0, 0])
    for row in sound["rows"]:
        per[row["expected"]][1] += 1
        per[row["expected"]][0] += row["hit"]
    for name, (hit, total) in sorted(per.items(), key=lambda kv: kv[1][0] / kv[1][1]):
        screen.info(f"  {name:16} {hit:3}/{total:3}  {hit / total:.2f}")

    wrong = collections.Counter(
        (row["expected"], row["chosen"])
        for row in sound["rows"]
        if not row["hit"] and row["chosen"]
    )
    screen.info(" ".join(str(x) for x in ["  top confusions:", wrong.most_common(10)]))
    missed = collections.Counter(row["expected"] for row in sound["rows"] if not row["mentioned"])
    screen.info(
        " ".join(str(x) for x in ["  not mentioned in the open answer:", missed.most_common(8)])
    )

    emotion = report["emotion"]
    screen.info(
        f"\n== emotion  n={emotion['n']} eight={emotion['all_eight']} "
        f"without_neutral={emotion['without_neutral']}"
    )
    per = collections.defaultdict(lambda: [0, 0])
    for row in emotion["rows"]:
        per[row["expected"]][1] += 1
        per[row["expected"]][0] += row["hit"]
    for name, (hit, total) in sorted(per.items(), key=lambda kv: kv[1][0] / kv[1][1]):
        screen.info(f"  {name:10} {hit:3}/{total:3}  {hit / total:.2f}")
    matrix = collections.Counter(
        (row["expected"], row["chosen"])
        for row in emotion["rows"]
        if row["chosen"] and not row["hit"]
    )
    screen.info(" ".join(str(x) for x in ["  top confusions:", matrix.most_common(10)]))

    speech = report["speech"]
    screen.info(f"\n== speech  n={speech['n']} wer={speech['word_error_rate']}")
    worst = sorted(speech["rows"], key=lambda row: -row["wer"])[:5]
    for row in worst:
        screen.info(f"  wer {row['wer']:.2f}  want {row['expected'][:40]!r}")
        screen.info(f"            heard {row['answer'][:60]!r}")


if __name__ == "__main__":
    main()
