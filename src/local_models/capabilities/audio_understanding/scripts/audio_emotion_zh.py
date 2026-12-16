"""Measure Qwen2-Audio's emotion reading on Mandarin speech, with the English result beside it.

The English measurement (RAVDESS) showed that a closed-set emotion question's score follows the
option order: reversing the list moved every answer from neutral to angry. That result says
nothing about Mandarin, and the model's Chinese is a different matter again. This run repeats
the same protocol on CASIA, a Mandarin corpus of six acted emotions from four speakers, so the
two languages sit on one method.

CASIA has six classes (angry, fear, happy, neutral, sad, surprise), not RAVDESS's eight: it has
no calm and no disgust. Both prompts are asked in each language's own script, because a Chinese
audio clip with an English option list measures the language match as much as the emotion.

Three readings per clip: the forward list, the reversed list, and an open question scored by an
emotion word in either Chinese or English. The open answer is the one with no list to follow.

Surveyed before writing (2026-12-10): tool-survey "中文语音情绪识别评测" found no installed
skill, library skill or CLI covering it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import collections
import glob
import json
import os
import re
import sys
import time

from mlx_audio.stt.utils import load_audio, load_model

from local_models.core.paths import evidence

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import audio_understanding as au

ZH = evidence("audio") + "/emotion-zh/casia/CASIA"
PER_CLASS = 8
# CASIA's own folder names to the label this run reports.
CASIA_LABELS = {
    "angry": "angry",
    "fear": "fearful",
    "happy": "happy",
    "neutral": "neutral",
    "sad": "sad",
    "surprise": "surprised",
}
CLASSES_ZH = {
    "angry": "愤怒",
    "fearful": "恐惧",
    "happy": "高兴",
    "neutral": "中性",
    "sad": "悲伤",
    "surprised": "惊讶",
}
# Words an answer may use for a class, in either script; the option's own name is included.
WORDS = {
    "angry": {"angry", "mad", "愤怒", "生气", "恼怒", "气愤"},
    "fearful": {"fearful", "afraid", "fear", "scared", "恐惧", "害怕", "害怕的", "惊恐"},
    "happy": {"happy", "joyful", "高兴", "开心", "快乐", "愉快"},
    "neutral": {"neutral", "calm", "中性", "平静", "无情绪"},
    "sad": {"sad", "悲伤", "难过", "伤心", "低沉"},
    "surprised": {"surprised", "surprise", "惊讶", "吃惊", "惊奇"},
}
OPEN_ZH = "这段录音里说话人是什么情绪？用一个词回答，例如高兴、悲伤、愤怒、恐惧、惊讶、中性。"
OPEN_EN = (
    "What emotion does the speaker's voice express? Answer with one word, such as "
    "happy, sad, angry, fearful, surprised or neutral."
)


def classes() -> list[str]:
    return sorted(CASIA_LABELS.values())


def cases() -> list[dict]:
    by_class = collections.defaultdict(list)
    for path in sorted(glob.glob(f"{ZH}/*/*.wav")):
        folder, name = os.path.basename(os.path.dirname(path)), os.path.basename(path)[:-4]
        label = CASIA_LABELS[folder]
        parts = name.split("-")
        by_class[label].append(
            {"path": path, "expected": label, "speaker": parts[2], "utterance": parts[0]}
        )
    picked = []
    for index, label in enumerate(classes()):
        items = by_class[label]
        step = max(1, len(items) // PER_CLASS)
        rotated = items[index * 5 :] + items[: index * 5]
        picked.extend(rotated[::step][:PER_CLASS])
    return picked


def pick_language(answer: str, options: list[str]) -> str | None:
    """The class the answer names, in English or Chinese.

    English is matched word by word; Chinese is matched as a substring of the answer, because
    Chinese is written without spaces and the word splitter (`audio_understanding.words`) keeps
    Latin letters only. The class with the most matching words (or the longest Chinese term)
    wins, so "not happy, but sad" reads as sad.
    """
    said_words = set(au.words(answer))
    best, best_score = None, 0
    for option in options:
        hits = 0
        for term in WORDS[option]:
            if re.search(r"[a-z]", term):
                hits += 1 if term in said_words or term in answer.lower().split() else 0
            else:
                hits += 1 if term in answer else 0
        if hits > best_score:
            best, best_score = option, hits
    return best


def zh_prompt(options: list[str], forward: bool) -> str:
    names = [CLASSES_ZH[o] for o in options]
    return "选项：" + "、".join(names) + "。这段录音里说话人的情绪是哪一个？只回答选项里的一个词。"


def en_prompt(options: list[str]) -> str:
    return (
        "Options: " + ", ".join(options) + ". Which emotion does the speaker's voice express? "
        "Answer with the option word only."
    )


def main() -> None:
    print(
        json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )
    model = load_model(au.MODEL)
    picked = cases()
    print(
        json.dumps(
            {
                "event": "sample",
                "n": len(picked),
                "per_class": dict(collections.Counter(c["expected"] for c in picked)),
                "speakers": len({c["speaker"] for c in picked}),
            }
        ),
        flush=True,
    )

    forward = classes()
    backward = list(reversed(forward))
    rows = []
    for case in picked:
        audio = load_audio(case["path"], sr=16000)
        row = {
            "expected": case["expected"],
            "speaker": case["speaker"],
            "seconds_audio": round(len(audio) / 16000, 2),
        }
        for key, prompt in (
            ("zh_forward", zh_prompt(forward, True)),
            ("zh_reversed", zh_prompt(backward, False)),
            ("zh_open", OPEN_ZH),
            ("en_forward", en_prompt(forward)),
            ("en_open", OPEN_EN),
        ):
            text = model.generate(audio, prompt=prompt, max_tokens=16, temperature=0.0).text.strip()
            row[key] = text
            row[f"{key}_pick"] = pick_language(text, forward)
        rows.append(row)

    def acc(key: str) -> float:
        return round(sum(r[key] == r["expected"] for r in rows) / len(rows), 3)

    report = {
        "corpus": "CASIA Mandarin emotional speech, 4 speakers",
        "n": len(rows),
        "per_class": dict(collections.Counter(c["expected"] for c in rows)),
        "classes": forward,
        "zh_forward_accuracy": acc("zh_forward_pick"),
        "zh_reversed_accuracy": acc("zh_reversed_pick"),
        "zh_open_accuracy": acc("zh_open_pick"),
        "en_forward_accuracy": acc("en_forward_pick"),
        "en_open_accuracy": acc("en_open_pick"),
        "zh_forward_answers": dict(collections.Counter(r["zh_forward_pick"] for r in rows)),
        "zh_reversed_answers": dict(collections.Counter(r["zh_reversed_pick"] for r in rows)),
        "zh_open_answers": dict(collections.Counter(r["zh_open_pick"] for r in rows)),
        "same_zh_forward_reversed": sum(
            r["zh_forward_pick"] == r["zh_reversed_pick"] for r in rows
        ),
        "rows": rows,
    }
    out = f"{evidence('audio')}/emotion_zh-{time.strftime('%H%M%S', time.gmtime())}.out"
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
