"""Check whether the emotion answers follow the option order rather than the voice.

All eight emotion classes were offered in one fixed order, neutral first, and neutral came back
for every clip. That is either a model that calls every reading neutral, or one that takes the
first option. This reruns a fixed sample with the list reversed and the same clips, and asks
directly about the two classes that scored zero and near-zero (calm, disgust) with their
options placed last. A model that names the same emotion whatever the order is answering the
question; one that always takes the first option is answering the list.

Surveyed before writing (2026-12-10): tool-survey "音频理解评测（环境声分类、语音内容、情绪）"
found no installed skill, library skill or CLI covering it.
"""

import json
import os
import sys
import time

from mlx_audio.stt.utils import load_audio, load_model

# The run uses `python -I`, which leaves the script's directory off sys.path.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import audio_understanding as au

MODEL = au.MODEL
SAMPLE = 48


def prompt_for(options: list[str]) -> str:
    return (
        "Options: " + ", ".join(options) + ". Which emotion does the speaker's voice express? "
        "Answer with the option word only."
    )


def main() -> None:
    print(json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}), flush=True)
    model = load_model(MODEL)
    cases = au.emotion_cases()
    step = max(1, len(cases) // SAMPLE)
    picked = cases[::step][:SAMPLE]
    reversed_options = list(reversed(au.EMOTIONS))
    forward = prompt_for(au.EMOTIONS)
    backward = prompt_for(reversed_options)

    rows = []
    for case in picked:
        audio = load_audio(case["path"], sr=16000)
        first = model.generate(audio, prompt=forward, max_tokens=8, temperature=0.0).text.strip()
        second = model.generate(audio, prompt=backward, max_tokens=8, temperature=0.0).text.strip()
        rows.append({"expected": case["expected"], "forward": first, "backward": second,
                     "forward_pick": au.pick(first, au.EMOTIONS), "backward_pick": au.pick(second, au.EMOTIONS)})

    def score(key: str) -> float:
        return round(sum(r[key] == r["expected"] for r in rows) / len(rows), 3)

    print(json.dumps({
        "event": "control", "n": len(rows),
        "forward_accuracy": score("forward_pick"), "reversed_accuracy": score("backward_pick"),
        "forward_answers": {v: sum(r["forward_pick"] == v for r in rows) for v in au.EMOTIONS},
        "reversed_answers": {v: sum(r["backward_pick"] == v for r in rows) for v in au.EMOTIONS},
        "same_answer_both_orders": sum(r["forward_pick"] == r["backward_pick"] for r in rows),
    }, ensure_ascii=False), flush=True)
    print(json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}), flush=True)


if __name__ == "__main__":
    main()
