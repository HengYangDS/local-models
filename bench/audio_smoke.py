"""Smoke-test Qwen2-Audio 4-bit on three ESC-50 clips before the full evaluation.

Loads the pinned 4-bit weights, asks a forced-choice question about each clip, and prints the
answer, the tokens and the time, so the full run's prompt format and cost are known before it
starts. Model work on the GPU, so it runs through the host ticket.

Surveyed before writing (2026-12-10): tool-survey "音频理解评测（环境声分类、语音内容、情绪）"
found no installed skill, library skill or CLI covering it.
"""

from paths import evidence

import json
import resource
import time

from mlx_audio.stt.utils import load_model

MODEL = evidence("audio") + "/models/qwen2-audio-7b-instruct-4bit"
CLIPS = f"{evidence('audio')}/env/ESC-50-master/audio"
CASES = [
    ("dog", f"{CLIPS}/1-100032-A-0.wav", "dog"),
    ("rain", f"{CLIPS}/1-17367-A-10.wav", "rain"),
    ("cat", f"{CLIPS}/1-34094-A-5.wav", "cat"),
]


def main() -> None:
    print(json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}), flush=True)
    t0 = time.perf_counter()
    model = load_model(MODEL)
    print(json.dumps({"event": "loaded", "seconds": round(time.perf_counter() - t0, 1)}), flush=True)

    for name, path, expected in CASES:
        prompt = (
            "Listen to this recording. Answer with one word from this list: "
            "dog, rain, cat, car horn, birds, wind. Answer with the word only."
        )
        t0 = time.perf_counter()
        out = model.generate(path, prompt=prompt, max_tokens=16, temperature=0.0)
        print(json.dumps({"event": "clip", "name": name, "expected": expected, "answer": out.text.strip(), "seconds": round(time.perf_counter() - t0, 2)}), flush=True)

    print(json.dumps({"event": "end", "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2)}), flush=True)


if __name__ == "__main__":
    main()
