"""Ask the environmental-sound question in Chinese, and on Chinese speech over a known background.

No public Mandarin corpus labels sound events, so this run measures the two Chinese questions a
Chinese build actually asks, each with an answer this machine can construct:

1. Same clips, Chinese question. Chinese builds ask the model in Chinese, but every sound
   measurement so far asked in English. Same 16 ESC-50 classes, same Chinese option list on the
   same clips: the gap between the two questions is the cost of asking in Chinese.

2. Speech over a background. In a talk-over-film setting the sound under the speech is the
   thing being judged. A Chinese sentence (the pinned voice, Kayan) is mixed with one of three
   known beds — a clip of rain, footsteps or siren, a clip of another class (dog), or nothing —
   at 10 dB, roughly the level of a voice heard over a street. The question asks
   what is heard behind the voice, and the answer is scored three ways: naming the bed's class
   when there is one, saying there is nothing when the bed is silence, and never naming a class
   that is not in the mix.

The beds are ESC-50 clips; the mask is the clip's own energy so the speech adds no extra target
class. The added sentence is loud enough that the speech recogniser reads the sentence back, so
a failure there is a mix problem and not a judgment.

Surveyed before writing (2026-12-10): tool-survey
"中文环境声识别评测（中文问句、中文语音叠加背景声）"
found no installed skill, library skill or CLI covering it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import csv
import json
import re
import resource
import time

import audio_understanding as au
import numpy as np
from mlx_audio.audio_io import write as write_wav
from mlx_audio.stt.utils import load_audio, load_model
from mlx_audio.tts.utils import load_model as load_tts

from local_models.core.paths import evidence, tool_cache

VOICE = tool_cache("narration-voice")
RECOGNISER = tool_cache("narration-recognizer")
ENV = au.ENV
OUT = evidence("audio")
BEDS = {"rain": 8, "footsteps": 6, "siren": 6}
# A bed of another class: the answer should name it too, not only the three target classes.
OTHER_BEDS = {"dog": 4}
ALL_BEDS = {**BEDS, **OTHER_BEDS}
SENTENCES = [
    "这段录音里，说话的人正在跟朋友商量周末去哪里。",
    "他提到上个月搬家的时候，很多东西都还没拆箱。",
    "路上有点吵，所以他说话的声音比平时大一些。",
]
ZH_OPTIONS = {
    "dog": "狗叫",
    "rain": "雨声",
    "cat": "猫叫",
    "car horn": "汽车喇叭",
    "chirping birds": "鸟鸣",
    "wind": "风声",
    "thunderstorm": "雷声",
    "clock tick": "钟表滴答",
    "footsteps": "脚步声",
    "laughing": "笑声",
    "clapping": "拍手",
    "siren": "警报声",
    "rooster": "公鸡打鸣",
    "crying baby": "婴儿哭",
    "door knock": "敲门声",
    "helicopter": "直升机",
}
ZH_WORDS = {
    "dog": {"狗", "狗叫", "犬吠"},
    "rain": {"雨", "下雨", "雨声"},
    "cat": {"猫", "猫叫"},
    "car horn": {"喇叭", "汽车喇叭", "鸣笛"},
    "chirping birds": {"鸟", "鸟叫", "鸟鸣", "鸟啼"},
    "wind": {"风", "风声"},
    "thunderstorm": {"雷", "打雷", "雷声", "雷雨"},
    "clock tick": {"滴答", "钟表", "时钟"},
    "footsteps": {"脚步", "脚步声"},
    "laughing": {"笑", "笑声", "大笑"},
    "clapping": {"拍手", "掌声"},
    "siren": {"警报", "警笛", "报警"},
    "rooster": {"鸡", "公鸡", "打鸣"},
    "crying baby": {"婴儿", "宝宝", "孩子哭"},
    "door knock": {"敲门", "门"},
    "helicopter": {"直升机", "飞机"},
}
DENIALS = (
    "没有",
    "没听到",
    "听不到",
    "不是",
    "无",
    "安静",
    "只有人声",
    "no ",
    "not ",
    "nothing",
    "silent",
    "none",
)
CLAUSES = re.compile(r"[，,。.;；:：!！?？\n]")


def zh_prompt() -> str:
    return (
        "选项："
        + "、".join(ZH_OPTIONS[n] for n in au.ESC_NAMES)
        + "。下面的录音里有什么声音？只回答选项里的一个词。"
    )


def background_prompt() -> str:
    return (
        "选项：" + "、".join(ZH_OPTIONS[n] for n in au.ESC_NAMES) + "、没有其他声音。"
        "说话人的声音背后还有什么声音？只回答一个词；如果没有别的声音，就回答「没有其他声音」。"
    )


def pick_zh(answer: str, options: list[str]) -> str | None:
    """The class the answer names in Chinese, or "nothing" for silence.

    A denial covers the rest of its clause, so "没有雨声" names no class and "不是狗叫，是警笛"
    names only the siren.
    """
    text = answer.strip().lower()
    positive = "\n".join(
        clause[: min([at for neg in DENIALS if (at := clause.find(neg)) >= 0], default=len(clause))]
        for clause in CLAUSES.split(text)
    )
    best = None
    for option in options:
        for term in ZH_WORDS[option]:
            if term in positive and (best is None or len(term) > len(best[1])):
                best = (option, term)
    if best:
        return best[0]
    if any(neg in text for neg in DENIALS):
        return "nothing"
    return None


def rms(x: np.ndarray) -> float:
    return float(np.sqrt((x**2).mean())) if len(x) else 0.0


def mix(speech: np.ndarray, bed: np.ndarray, snr_db: float) -> np.ndarray:
    """Scale the bed to the speech level at the requested SNR and add them."""
    count = max(len(speech), len(bed))
    speech = np.pad(speech, (0, count - len(speech)))
    bed = np.pad(bed, (0, count - len(bed)))
    scale = rms(speech) / max(rms(bed), 1e-9) / (10 ** (snr_db / 20))
    mixed = speech + bed * scale
    peak = float(np.abs(mixed).max())
    if peak > 0.98:
        mixed *= 0.98 / peak
    return mixed.astype(np.float32)


def speak(model, text: str):
    """(audio, sample rate) of the synthesized sentence, at the voice's own rate."""
    parts, rate = [], None
    for result in model.generate(
        text=text, lang_code="Chinese", temperature=0.7, top_p=0.9, max_tokens=400
    ):
        parts.append(np.asarray(result.audio, dtype=np.float32))
        rate = getattr(result, "sample_rate", rate)
    return np.concatenate(parts), rate or 16000


def resample(audio: np.ndarray, rate: int, target: int = 16000) -> np.ndarray:
    """Linear resampling: the beds and the recogniser are at 16 kHz, the voice need not be."""
    if rate == target or not len(audio):
        return audio.astype(np.float32)
    count = int(round(len(audio) * target / rate))
    return np.interp(np.linspace(0, len(audio) - 1, count), np.arange(len(audio)), audio).astype(
        np.float32
    )


def clip_tag(path: str) -> str:
    """A clip's file stem: unique per ESC-50 clip, unlike the first four characters."""
    return os.path.splitext(os.path.basename(path))[0]


def esc_pool(category: str, need: int, avoid_src: set[str]) -> list[dict]:
    with open(f"{ENV}/ESC-50-master/meta/esc50.csv") as fh:
        rows = [
            r
            for r in csv.DictReader(fh)
            if r["category"] == category and r["src_file"] not in avoid_src
        ]
    rows.sort(key=lambda r: r["filename"])
    step = max(1, len(rows) // need)
    return [
        {"path": f"{ENV}/ESC-50-master/audio/{r['filename']}", "expected": au.ESC_LABELS[category]}
        for r in rows[::step][:need]
    ]


def main() -> None:
    print(
        json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )
    loaded_at = time.perf_counter()
    ears = load_model(au.MODEL)
    print(
        json.dumps({"event": "loaded", "seconds": round(time.perf_counter() - loaded_at, 1)}),
        flush=True,
    )

    # 1. The same clips, asked in Chinese.
    cases = au.esc_cases()
    rows = []
    for case in cases:
        audio = load_audio(case["path"], sr=16000)
        answer = ears.generate(
            audio, prompt=zh_prompt(), max_tokens=12, temperature=0.0
        ).text.strip()
        chosen = pick_zh(answer, au.ESC_NAMES)
        if chosen == "nothing":
            chosen = None  # part 1 offers no "nothing" option
        rows.append({**case, "answer": answer, "chosen": chosen, "hit": chosen == case["expected"]})
    zh = {
        "n": len(rows),
        "accuracy": round(sum(r["hit"] for r in rows) / len(rows), 3),
        "unparsed": sum(1 for r in rows if r["chosen"] is None),
        "rows": rows,
    }
    print(
        json.dumps({"event": "zh_question", **{k: v for k, v in zh.items() if k != "rows"}}),
        flush=True,
    )

    # 2. Chinese speech over a known background.
    voice = load_tts(VOICE)
    recogniser = load_model(RECOGNISER)
    os.makedirs(f"{OUT}/mixes", exist_ok=True)
    mixes, readbacks = [], []
    pools = {category: esc_pool(category, need, set()) for category, need in ALL_BEDS.items()}
    first_tag = {category: clip_tag(beds[0]["path"]) for category, beds in pools.items()}
    for index, sentence in enumerate(SENTENCES):
        speech, rate = speak(voice, sentence)
        speech = resample(speech, rate, 16000)
        # The same speech with no bed, once per sentence: the clip depends only on the speech, and
        # the answer must say there is nothing else.
        path = f"{OUT}/mixes/{index}-alone.wav"
        write_wav(path, mix(speech, np.zeros_like(speech), 10.0), 16000)
        mixes.append({"path": path, "bed_class": None, "kind": "speech_only", "base": None})
        for category, beds in pools.items():
            for bed in beds:
                bed_pcm = np.asarray(load_audio(bed["path"], sr=16000))
                tag = clip_tag(bed["path"])
                # The bed is a clip of its own class, so its label is that class: naming it is
                # right.
                path = f"{OUT}/mixes/{index}-{category}-bed-{tag}.wav"
                write_wav(path, mix(speech, bed_pcm, 10.0), 16000)
                mixes.append(
                    {"path": path, "bed_class": bed["expected"], "kind": "bed", "base": category}
                )
                # One read-back per bed class, on the mix with the bed (not the speech-only clip):
                # if the speech is unintelligible, a low score is the mix's fault.
                if index == 0 and tag == first_tag[category]:
                    heard = recogniser.generate(path, language="Chinese").text
                    readbacks.append({"category": category, "sentence": sentence, "heard": heard})

    scored = []
    for mix_case in mixes:
        audio = load_audio(mix_case["path"], sr=16000)
        answer = ears.generate(
            audio, prompt=background_prompt(), max_tokens=16, temperature=0.0
        ).text.strip()
        chosen = pick_zh(answer, au.ESC_NAMES)
        scored.append({**mix_case, "answer": answer, "chosen": chosen})
        print(
            json.dumps(
                {"event": "mix", **{k: v for k, v in scored[-1].items() if k != "path"}},
                ensure_ascii=False,
            ),
            flush=True,
        )

    with_bed = [r for r in scored if r["kind"] != "speech_only"]
    speech_only = [r for r in scored if r["kind"] == "speech_only"]
    by_base = {}
    for category in ALL_BEDS:
        rows_of = [r for r in with_bed if r["base"] == category]
        by_base[category] = round(
            sum(r["chosen"] == r["bed_class"] for r in rows_of) / max(len(rows_of), 1), 3
        )
    report = {
        "zh_question": {k: v for k, v in zh.items()},
        "readbacks": readbacks,
        "mixes": scored,
        "mix_scores": {
            "n_with_bed": len(with_bed),
            "named_bed": round(
                sum(r["chosen"] == r["bed_class"] for r in with_bed) / max(len(with_bed), 1), 3
            ),
            "n_speech_only": len(speech_only),
            "said_nothing": round(
                sum(r["chosen"] == "nothing" for r in speech_only) / max(len(speech_only), 1), 3
            ),
            "hallucinated": sum(1 for r in speech_only if r["chosen"] not in (None, "nothing")),
            "named_wrong_class": sum(
                1 for r in with_bed if r["chosen"] not in (None, "nothing", r["bed_class"])
            ),
            "by_bed_class": by_base,
        },
    }
    out = f"{OUT}/audio_zh_sound-{time.strftime('%H%M%S', time.gmtime())}.out"
    with open(out, "w") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print(json.dumps({"event": "scored", **report["mix_scores"]}, ensure_ascii=False), flush=True)
    print(json.dumps({"event": "wrote", "path": out}), flush=True)
    print(
        json.dumps(
            {
                "event": "end",
                "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2),
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
