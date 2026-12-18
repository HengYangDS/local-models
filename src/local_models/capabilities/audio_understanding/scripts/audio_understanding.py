"""Measure Qwen2-Audio-7B-Instruct (4-bit, MLX) on three audio-understanding tasks.

Every earlier measurement on this host either fed the model text or read a picture. This asks
whether a local model can hear: what an environmental sound is, what emotion a speaker
expresses, and what a speaker said. Each task has a public corpus with a label per clip.

Prompts were chosen by measurement, not by taste (2026-12-10): asking "Which
one of these is it: <list>?" makes the model echo the list, so the token cap cuts it mid-list
and the scorer reads an option the model never chose. "Options: <list>. Which option matches
this recording? Answer with the option word only." returns one word. The sound task is scored
twice, under that closed-set prompt and under an open "what can you hear" prompt, so the two
kinds of error stay separate: choosing the wrong option, and not hearing the sound at all.

- Sound. ESC-50, 16 of its 50 categories, sampled evenly across the five folds.
- Emotion. RAVDESS speech set; the file name carries the emotion (01 neutral ... 08 surprised).
  Scored over all eight and again without neutral.
- Speech. LibriSpeech dummy clips, the corpus transcript as the answer, word error rate.

Sampling is greedy and answers are capped short, so a rerun should repeat the answers. The
audio is read through mlx_audio's own loader, which resamples and decodes FLAC; the Python
`wave` module reads neither.

Model work on the GPU, so it runs through the host ticket.

Surveyed before writing (2026-12-10): tool-survey "音频理解评测（环境声分类、语音内容、情绪）"
found no installed skill, library skill or CLI covering it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import csv
import glob
import json
import re
import resource
import time

from mlx_audio.stt.utils import load_audio, load_model

from local_models.core.paths import evidence

MODEL = evidence("audio") + "/models/qwen2-audio-7b-instruct-4bit"
ENV = evidence("audio") + "/env"
EMO = evidence("audio") + "/emotion"
ASR = evidence("align") + "/real"
OUT = evidence("audio")

ESC_LABELS = {
    "dog": "dog",
    "rain": "rain",
    "cat": "cat",
    "car_horn": "car horn",
    "chirping_birds": "chirping birds",
    "wind": "wind",
    "thunderstorm": "thunderstorm",
    "clock_tick": "clock tick",
    "footsteps": "footsteps",
    "laughing": "laughing",
    "clapping": "clapping",
    "siren": "siren",
    "rooster": "rooster",
    "crying_baby": "crying baby",
    "door_wood_knock": "door knock",
    "helicopter": "helicopter",
}
ESC_NAMES = sorted(set(ESC_LABELS.values()))
RAVDESS = {
    "01": "neutral",
    "02": "calm",
    "03": "happy",
    "04": "sad",
    "05": "angry",
    "06": "fearful",
    "07": "disgust",
    "08": "surprised",
}
EMOTIONS = ["neutral", "calm", "happy", "sad", "angry", "fearful", "disgust", "surprised"]
# A word the model uses for one of the options that the option's own stem does not reach.
ALIASES = {
    "laughing": {"laughter", "laugh"},
    "chirping birds": {"chirp", "birds"},
    "door knock": {"knocking", "knock"},
    "clock tick": {"ticking", "tick"},
}
SAMPLE = {"sound": 320, "emotion": 192}


def words(text: str) -> list[str]:
    # An apostrophe inside a word stays (don't); quotes around a word do not ('dog' -> dog).
    return re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)*", text.lower())


def heard(said: list[str], option_word: str) -> bool:
    forms = {
        option_word,
        option_word + "s",
        option_word + "es",
        option_word + "ing",
        option_word + "ed",
    }
    return any(word in forms for word in said)


def pick(answer: str, options: list[str]) -> str | None:
    """The option the answer names, read word by word.

    Word by word rather than as a substring: "birds chirping" names the option "chirping
    birds", and a substring test would also read "window" as "wind".
    """
    said = words(answer)
    found = []
    for option in options:
        if all(heard(said, w) for w in words(option)):
            found.append(option)
        elif ALIASES.get(option, set()) & set(said):
            found.append(option)
    # Naming several options is not an answer: an echoed list or "dog or cat" is unparsed.
    return found[0] if len(found) == 1 else None


def edit_distance(a: list[str], b: list[str]) -> int:
    previous = list(range(len(b) + 1))
    for i, wa in enumerate(a, 1):
        current = [i]
        for j, wb in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (wa != wb)))
        previous = current
    return previous[-1]


def esc_cases() -> list[dict]:
    with open(f"{ENV}/ESC-50-master/meta/esc50.csv") as fh:
        rows = list(csv.DictReader(fh))
    cases = [
        {
            "path": f"{ENV}/ESC-50-master/audio/{row['filename']}",
            "expected": ESC_LABELS[row["category"]],
            "fold": row["fold"],
            "category": row["category"],
        }
        for row in rows
        if row["category"] in ESC_LABELS
    ]
    step = max(1, len(cases) // SAMPLE["sound"])
    return cases[::step][: SAMPLE["sound"]]


def emotion_cases() -> list[dict]:
    kept, seen = [], set()
    for path in sorted(glob.glob(f"{EMO}/Actor_*/*.wav")):
        parts = os.path.basename(path).split("-")
        key = (parts[6][:2], parts[2])  # one clip per actor and emotion
        if key in seen:
            continue
        seen.add(key)
        kept.append({"path": path, "expected": RAVDESS[parts[2]], "actor": parts[6][:2]})
    step = max(1, len(kept) // SAMPLE["emotion"])
    return kept[::step][: SAMPLE["emotion"]]


def speech_cases() -> list[dict]:
    with open(f"{ASR}/manifest.json") as fh:
        manifest = json.load(fh)
    # The manifest's path records the old host location; the clips sit beside the manifest.
    return [
        {"path": os.path.join(ASR, os.path.basename(m["path"])), "expected": m["text"]}
        for m in manifest
    ]


SOUND_CLOSED = (
    f"Options: {', '.join(ESC_NAMES)}. Which option matches the sound in this recording? "
    "Answer with the option word only."
)
SOUND_OPEN = "What sounds can you hear in this recording? Answer in a few words."
EMOTION_PROMPT = (
    "Options: " + ", ".join(EMOTIONS) + ". Which emotion does the speaker's voice express? "
    "Answer with the option word only."
)
SPEECH_PROMPT = "Transcribe the speech. Answer with the words only."


def ask(model, path: str, prompt: str, max_tokens: int) -> tuple[str, float]:
    audio = load_audio(path, sr=16000)
    t0 = time.perf_counter()
    out = model.generate(audio, prompt=prompt, max_tokens=max_tokens, temperature=0.0)
    return out.text.strip(), round(time.perf_counter() - t0, 2)


def run_sound(model) -> dict:
    cases, rows = esc_cases(), []
    for i, case in enumerate(cases, 1):
        closed, seconds = ask(model, case["path"], SOUND_CLOSED, 10)
        opened, _ = ask(model, case["path"], SOUND_OPEN, 40)
        chosen = pick(closed, ESC_NAMES)
        rows.append(
            {
                **case,
                "closed": closed,
                "chosen": chosen,
                "hit": chosen == case["expected"],
                "open": opened,
                "mentioned": pick(opened, [case["expected"]]) is not None,
                "seconds": seconds,
            }
        )
        if i % 40 == 0:
            hits = sum(r["hit"] for r in rows)
            said = sum(r["mentioned"] for r in rows)
            print(
                json.dumps(
                    {
                        "event": "sound",
                        "done": i,
                        "of": len(cases),
                        "closed_accuracy": round(hits / i, 3),
                        "open_recall": round(said / i, 3),
                    }
                ),
                flush=True,
            )
    return {
        "n": len(rows),
        "closed_accuracy": round(sum(r["hit"] for r in rows) / len(rows), 3),
        "open_recall": round(sum(r["mentioned"] for r in rows) / len(rows), 3),
        "unparsed": sum(1 for r in rows if r["chosen"] is None),
        "rows": rows,
    }


def run_emotion(model) -> dict:
    cases = emotion_cases()
    if not cases:
        raise SystemExit(f"no RAVDESS clips under {EMO}")
    rows = []
    for i, case in enumerate(cases, 1):
        answer, seconds = ask(model, case["path"], EMOTION_PROMPT, 8)
        chosen = pick(answer, EMOTIONS)
        rows.append(
            {
                **case,
                "answer": answer,
                "chosen": chosen,
                "hit": chosen == case["expected"],
                "seconds": seconds,
            }
        )
        if i % 40 == 0:
            print(json.dumps({"event": "emotion", "done": i, "of": len(cases)}), flush=True)
    lit = [r for r in rows if r["expected"] != "neutral"]
    return {
        "n": len(rows),
        "all_eight": round(sum(r["hit"] for r in rows) / len(rows), 3),
        "without_neutral": round(sum(r["hit"] for r in lit) / len(lit), 3),
        "unparsed": sum(1 for r in rows if r["chosen"] is None),
        "rows": rows,
    }


def run_speech(model) -> dict:
    cases, rows, errors, expected = speech_cases(), [], 0, 0
    for i, case in enumerate(cases, 1):
        answer, seconds = ask(model, case["path"], SPEECH_PROMPT, 200)
        want = words(case["expected"])
        distance = edit_distance(words(answer), want)
        errors += distance
        expected += len(want)
        rows.append(
            {
                **case,
                "answer": answer,
                "wer": round(distance / max(len(want), 1), 3),
                "seconds": seconds,
            }
        )
        if i % 10 == 0:
            print(
                json.dumps(
                    {
                        "event": "speech",
                        "done": i,
                        "of": len(cases),
                        "wer": round(errors / max(expected, 1), 3),
                    }
                ),
                flush=True,
            )
    return {"n": len(rows), "word_error_rate": round(errors / max(expected, 1), 4), "rows": rows}


def main() -> None:
    # Every case list is read before the model loads, so a missing corpus fails at once.
    for name, cases in (
        ("ESC-50", esc_cases()),
        ("RAVDESS", emotion_cases()),
        ("speech", speech_cases()),
    ):
        if not cases:
            raise SystemExit(f"no {name} cases found")
    print(
        json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )
    t0 = time.perf_counter()
    model = load_model(MODEL)
    print(
        json.dumps(
            {
                "event": "loaded",
                "seconds": round(time.perf_counter() - t0, 1),
                "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2),
            }
        ),
        flush=True,
    )

    report = {"sound": run_sound(model), "emotion": run_emotion(model), "speech": run_speech(model)}
    report["peak_rss_gb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2)
    out = f"{OUT}/audio_understanding-{time.strftime('%H%M%S', time.gmtime())}.out"
    with open(out, "w") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print(
        json.dumps(
            {
                "event": "scored",
                "sound_closed": report["sound"]["closed_accuracy"],
                "sound_open": report["sound"]["open_recall"],
                "emotion_eight": report["emotion"]["all_eight"],
                "emotion_lit": report["emotion"]["without_neutral"],
                "wer": report["speech"]["word_error_rate"],
                "peak_rss_gb": report["peak_rss_gb"],
            }
        ),
        flush=True,
    )
    print(json.dumps({"event": "wrote", "path": out}), flush=True)
    print(
        json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )


if __name__ == "__main__":
    main()
