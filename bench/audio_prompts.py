"""Find a prompt that makes Qwen2-Audio answer a closed-set question with one option.

The first evaluation attempt asked "Which one of these is it: dog, rain, cat, ...?" and the
model echoed the option list back, so the token cap cut it mid-list and the scorer picked an
option the model never meant. An open question ("What sounds can you hear?") answered
correctly on the same clips. This run compares prompt shapes on a fixed sample, so the
evaluation can use one shape that yields a short answer.

Surveyed before writing (2026-12-10): tool-survey "音频理解评测（环境声分类、语音内容、情绪）"
found no installed skill, library skill or CLI covering it.
"""

from paths import evidence

import json
import time

import numpy as np
from mlx_audio.stt.utils import load_audio, load_model

MODEL = evidence("audio") + "/models/qwen2-audio-7b-instruct-4bit"
CLIPS = evidence("audio") + "/env/ESC-50-master/audio"
SOUND = [
    ("dog", "1-100032-A-0.wav"),
    ("cat", "1-34094-A-5.wav"),
    ("rain", "1-17367-A-10.wav"),
    ("helicopter", "5-220955-A-40.wav"),
    ("footsteps", "5-51149-A-25.wav"),
    ("laughing", "5-263775-B-26.wav"),
]
VARIANTS = {
    "open": "What sounds can you hear in this recording? Answer in a few words.",
    "name_one": "Name the single most prominent sound in this recording, in one or two words.",
    "classify_prefix": (
        "Classify the sound in this recording as one of: dog, rain, cat, car horn, chirping birds, "
        "wind, thunderstorm, clock tick, footsteps, laughing, clapping, siren, rooster, crying baby, "
        "door knock, helicopter. The sound is"
    ),
    "classify_short": (
        "Options: dog, rain, cat, car horn, chirping birds, wind, thunderstorm, clock tick, footsteps, "
        "laughing, clapping, siren, rooster, crying baby, door knock, helicopter. "
        "Which option matches this recording? Answer with the option word only."
    ),
}


def main() -> None:
    print(json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}), flush=True)
    model = load_model(MODEL)
    for name, filename in SOUND:
        audio = np.array(load_audio(f"{CLIPS}/{filename}", sr=16000))
        line = {"event": "clip", "expected": name}
        for key, prompt in VARIANTS.items():
            t0 = time.perf_counter()
            line[key] = model.generate(audio, prompt=prompt, max_tokens=24, temperature=0.0).text.strip()
            line[f"{key}_s"] = round(time.perf_counter() - t0, 2)
        print(json.dumps(line, ensure_ascii=False), flush=True)
    print(json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}), flush=True)


if __name__ == "__main__":
    main()
