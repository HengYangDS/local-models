"""Measure emotion recognition without the option-order artifact.

The evaluation's emotion prompt offered eight classes in one order and the model answered
neutral for 24 of 24 neutral clips and for 22 of 24 calm ones. A control on 48 sampled clips
(imagined balanced, in fact not) showed the answers follow the list: with the list reversed the
model stopped saying neutral and said angry 47 times. So the score measured the option order,
not the voice.

This run fixes that with a balanced sample (6 clips per emotion, 24 actors) and compares three
prompts on the same clips: the forward list, the reversed list, and an open question scored by
which emotion word the answer uses. The open question is the one that has no list to follow, so
its accuracy is the one worth reporting as the model's emotion reading.

Surveyed before writing (2026-12-10): tool-survey "音频理解评测（环境声分类、语音内容、情绪）"
found no installed skill, library skill or CLI covering it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import collections
import json
import os
import sys
import time

from mlx_audio.stt.utils import load_audio, load_model

from local_models.core.paths import evidence

# The run uses `python -I`, which leaves the script's directory off sys.path.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import audio_understanding as au

PER_CLASS = 6
OPEN = (
    "How does the speaker sound in this recording? Describe the emotion in one word, "
    "such as happy, sad, angry, calm, fearful, disgusted, surprised or neutral."
)
SYNONYMS = {
    "neutral": {"neutral", "flat", "monotone", "unemotional", "calm"},
    "calm": {"calm", "relaxed", "serene", "peaceful", "neutral"},
    "happy": {"happy", "joyful", "cheerful", "glad", "amused"},
    "sad": {"sad", "sorrowful", "melancholy", "upset", "unhappy"},
    "angry": {"angry", "mad", "furious", "irritated", "annoyed"},
    "fearful": {"fearful", "afraid", "scared", "anxious", "nervous"},
    "disgust": {"disgust", "disgusted", "disgusting", "repulsed"},
    "surprised": {"surprised", "surprise", "astonished", "amazed", "shocked"},
}


def open_pick(answer: str) -> str | None:
    """The emotion the open answer names, by synonym; the first match in a fixed order."""
    said = set(au.words(answer))
    for emotion in au.EMOTIONS:
        if SYNONYMS[emotion] & said:
            return emotion
    return None


def main() -> None:
    print(
        json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )
    model = load_model(au.MODEL)

    by_emotion = collections.defaultdict(list)
    for case in au.emotion_cases():
        by_emotion[case["expected"]].append(case)
    picked = []
    for index, emotion in enumerate(au.EMOTIONS):
        cases = by_emotion[emotion]
        step = max(1, len(cases) // PER_CLASS)
        # Each class starts at a different offset, so the six picks of one class are not the
        # same six actors as every other class's.
        rotated = cases[index * 3 :] + cases[: index * 3]
        picked.extend(rotated[::step][:PER_CLASS])
    print(
        json.dumps(
            {
                "event": "sample",
                "n": len(picked),
                "per_class": {e: sum(1 for c in picked if c["expected"] == e) for e in au.EMOTIONS},
                "actors": len({c["actor"] for c in picked}),
            }
        ),
        flush=True,
    )

    forward = (
        "Options: " + ", ".join(au.EMOTIONS) + ". Which emotion does the speaker's voice "
        "express? Answer with the option word only."
    )
    backward = (
        "Options: " + ", ".join(reversed(au.EMOTIONS)) + ". Which emotion does the speaker's "
        "voice express? Answer with the option word only."
    )

    rows = []
    for case in picked:
        audio = load_audio(case["path"], sr=16000)
        fwd = model.generate(audio, prompt=forward, max_tokens=8, temperature=0.0).text.strip()
        rev = model.generate(audio, prompt=backward, max_tokens=8, temperature=0.0).text.strip()
        opn = model.generate(audio, prompt=OPEN, max_tokens=16, temperature=0.0).text.strip()
        rows.append(
            {
                "expected": case["expected"],
                "actor": case["actor"],
                "forward": fwd,
                "forward_pick": au.pick(fwd, au.EMOTIONS),
                "reversed": rev,
                "reversed_pick": au.pick(rev, au.EMOTIONS),
                "open": opn,
                "open_pick": open_pick(opn),
            }
        )

    def acc(key: str) -> float:
        return round(sum(r[key] == r["expected"] for r in rows) / len(rows), 3)

    report = {
        "n": len(rows),
        "forward_accuracy": acc("forward_pick"),
        "reversed_accuracy": acc("reversed_pick"),
        "open_accuracy": acc("open_pick"),
        "forward_answers": dict(collections.Counter(r["forward_pick"] for r in rows)),
        "reversed_answers": dict(collections.Counter(r["reversed_pick"] for r in rows)),
        "open_answers": dict(collections.Counter(r["open_pick"] for r in rows)),
        "same_forward_reversed": sum(r["forward_pick"] == r["reversed_pick"] for r in rows),
        "rows": rows,
    }
    out = f"{evidence('audio')}/emotion_control-{time.strftime('%H%M%S', time.gmtime())}.out"
    with open(out, "w") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print(
        json.dumps({k: v for k, v in report.items() if k != "rows"}, ensure_ascii=False), flush=True
    )
    print(json.dumps({"event": "wrote", "path": out}), flush=True)
    print(
        json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )


if __name__ == "__main__":
    main()
