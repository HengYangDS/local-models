"""Isolate why two of three ESC-50 clips came back as the same wrong answer.

Three comparisons on the same clips: the model's own file loader against the caller's
16 kHz array (which is what the evaluation feeds), a forced-choice prompt against an open
one, and one long clip against its first five seconds. If the path form and the array form
disagree, the preprocessing is at fault; if the open prompt names the sound the forced-choice
list rejected, the prompt is.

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
CASES = [("dog", "1-100032-A-0.wav"), ("cat", "1-34094-A-5.wav"), ("rain", "1-17367-A-10.wav")]
FORCED = ("Listen to this recording. Which one of these is it: dog, rain, cat, car horn, chirping birds, "
          "wind, thunderstorm, clock tick, footsteps, laughing, clapping, siren, rooster, crying baby, "
          "door knock, helicopter? Answer with the name only, no other words.")
OPEN = "What sounds can you hear in this recording? Answer in a few words."


def main() -> None:
    print(json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}), flush=True)
    model = load_model(MODEL)
    for name, filename in CASES:
        path = f"{CLIPS}/{filename}"
        by_path, seconds_path = model.generate(path, prompt=FORCED, max_tokens=12, temperature=0.0).text.strip(), 0
        array = np.array(load_audio(path, sr=16000))
        by_array = model.generate(array, prompt=FORCED, max_tokens=12, temperature=0.0).text.strip()
        opened = model.generate(path, prompt=OPEN, max_tokens=40, temperature=0.0).text.strip()
        raw = np.array(load_audio(path, sr=16000))
        print(json.dumps({
            "event": "case", "name": name,
            "array_len": int(raw.shape[0]), "array_rms": round(float(np.sqrt((raw ** 2).mean())), 5),
            "array_peak": round(float(np.abs(raw).max()), 4),
            "forced_by_path": by_path, "forced_by_array": by_array, "open": opened,
        }, ensure_ascii=False), flush=True)
    print(json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}), flush=True)


if __name__ == "__main__":
    main()
