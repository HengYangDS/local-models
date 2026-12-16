"""Measure Chinese speech recognition on human speech under real noise.

The report's only noise reading is five synthetic sentences mixed with white noise. Real
builds meet the opposite: human speech under street, office and crowd noise. This run keeps
the speech human and the reference known, and changes only what is mixed under it.

Source speech: FLEURS cmn_hans_cn test clips, which carry their own transcript.

Four kinds of noise, each scaled to the requested signal-to-noise ratio by RMS, measured at
four levels (20, 10, 5, 0 dB) plus a clean baseline on the same clips. One bed is drawn per
clip and kind and reused across the four levels, so the level is the only thing that changes
between cells:

- white: Gaussian noise, the control that ties this run to the earlier five-sentence table.
- street: real recordings from ESC-50 — footsteps, car horns, rain, wind, dogs, sirens, doors,
  laughter. Each utterance draws its own set of classes and offsets, so no single bed stands
  in for "the street".
- babble: four Mandarin speakers from CASIA summed at equal level, tiled to the utterance
  length. Speech masking speech is the hardest case for a recogniser, because the masker has
  the same spectral shape as the target. The speakers are not the ones being recognised. Built
  from 1.6-second clips, so the bed repeats a hand's width of speech over and over.
- crowd: DEMAND's PCAFETER, five minutes of a recording made in a university cafeteria, taken
  as a real recording of people talking over each other rather than built from short clips.
  The bed is a window into that recording, and each clip starts at a different offset.

Both local models are measured, 0.6B (the one filmkit runs) and the 1.7B pick, so the answer
says which to use when the recording is not clean. Scoring keeps the report's two numbers:
raw character error rate, and the same rate after Chinese numerals are folded to digits.

Each mixed file is written out, so a disputed cell can be listened to.

Model work on the GPU, so it runs through the host ticket.

Surveyed before writing (2026-12-10): tool-survey "中文语音识别在真实环境噪声下的字错率评测
（信噪比梯度、babble）" found no installed skill, library skill or CLI covering it.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import argparse
import collections
import csv
import glob
import json
import os
import random
import resource
import sys
import time

import numpy as np
from mlx_audio.audio_io import write as write_wav
from mlx_audio.stt.utils import load_audio, load_model

from local_models.core.paths import evidence, tool_cache

MODELS = {
    "0.6b": tool_cache("narration-recognizer"),
    "1.7b": evidence("asr-zh") + "/models/qwen3-asr-1.7b-bf16",
}
ESC = evidence("audio") + "/env/ESC-50-master"
CASIA = evidence("audio") + "/emotion-zh/casia/CASIA"
CROWD = evidence("asr-zh") + "/noise/demand"
OUT = evidence("asr-zh") + "/noise"

import asr_zh  # noqa: E402  the clip lists, normaliser and edit counter
import asr_zh_numbers  # noqa: E402  the numeral fold

# Classes a microphone actually picks up, so "street" is not one birdsong clip on repeat.
STREET_CLASSES = [
    "footsteps",
    "car_horn",
    "rain",
    "wind",
    "dog",
    "siren",
    "door_wood_knock",
    "laughing",
    "clapping",
    "thunderstorm",
    "helicopter",
    "clock_tick",
]
SNRS = [20.0, 10.0, 5.0, 0.0]
BABBLE_VOICES = 4


def rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(x**2))) if x.size else 0.0


def tile(x: np.ndarray, length: int, rng: random.Random) -> np.ndarray:
    """`x` repeated to exactly `length` samples, starting at a random offset."""
    if x.size == 0:
        return np.zeros(length, dtype=np.float32)
    start = rng.randrange(x.size)
    rolled = np.concatenate([x[start:], x[:start]])
    repeats = int(np.ceil(length / rolled.size))
    return np.tile(rolled, repeats)[:length].astype(np.float32)


def esc_beds() -> dict[str, list[str]]:
    by_class = collections.defaultdict(list)
    for row in csv.DictReader(open(f"{ESC}/meta/esc50.csv")):
        if row["category"] in STREET_CLASSES:
            by_class[row["category"]].append(f"{ESC}/audio/{row['filename']}")
    for paths in by_class.values():
        paths.sort()
    return by_class


def casia_voices() -> dict[str, list[str]]:
    """One clip list per CASIA speaker, so babble holds several distinct voices."""
    by_speaker = collections.defaultdict(list)
    for folder in sorted(os.listdir(CASIA)):
        root = f"{CASIA}/{folder}"
        if not os.path.isdir(root):
            continue
        for name in sorted(os.listdir(root)):
            if name.endswith(".wav"):
                speaker = name.split("-")[2]
                by_speaker[speaker].append(f"{root}/{name}")
    return dict(by_speaker)


class Noise:
    """Draws one bed of a named kind, at the length the utterance needs."""

    def __init__(self, seed: int = 20261210):
        self.rng = random.Random(seed)
        self.street = esc_beds()
        self.voices = casia_voices()
        self.voice_names = sorted(self.voices)
        self.cache: dict[str, np.ndarray] = {}

    def esc(self, path: str) -> np.ndarray:
        if path not in self.cache:
            self.cache[path] = np.asarray(load_audio(path, sr=16000), dtype=np.float32)
        return self.cache[path]

    def voice(self, path: str) -> np.ndarray:
        if path not in self.cache:
            self.cache[path] = np.asarray(load_audio(path, sr=16000), dtype=np.float32)
        return self.cache[path]

    def crowd(self) -> np.ndarray:
        """The cafeteria recording as one buffer, loaded once."""
        if "crowd" not in self.cache:
            paths = sorted(glob.glob(f"{CROWD}/pca_*.wav"))
            if not paths:
                raise SystemExit(f"no DEMAND cafeteria chunks under {CROWD}")
            self.cache["crowd"] = np.concatenate(
                [np.asarray(load_audio(p, sr=16000), dtype=np.float32) for p in paths]
            )
        return self.cache["crowd"]

    def draw(self, kind: str, length: int, index: int = 0) -> np.ndarray:
        if kind == "white":
            return (
                np.random.default_rng(self.rng.randrange(2**31))
                .standard_normal(length)
                .astype(np.float32)
            )
        if kind == "street":
            # Three different classes, tiled and summed: overlapping sources, as on a street.
            picked = self.rng.sample(STREET_CLASSES, 3)
            parts = []
            for category in picked:
                path = self.rng.choice(self.street[category])
                parts.append(tile(self.esc(path), length, self.rng))
            bed = np.sum(parts, axis=0)
            return (bed / max(np.abs(bed).max(), 1e-9)).astype(np.float32)
        if kind == "crowd":
            buffer = self.crowd()
            # A window at a different offset per clip, so the 100 utterances do not all sit on
            # the same eleven seconds of cafeteria.
            span = max(len(buffer) - length, 1)
            start = (index * length + self.rng.randrange(span)) % span
            bed = buffer[start : start + length]
            if len(bed) < length:
                bed = np.concatenate([bed, buffer[: length - len(bed)]])
            return (bed / max(np.abs(bed).max(), 1e-9)).astype(np.float32)
        if kind == "babble":
            picked = self.rng.sample(self.voice_names, min(BABBLE_VOICES, len(self.voice_names)))
            parts = [
                tile(self.voice(self.rng.choice(self.voices[name])), length, self.rng)
                for name in picked
            ]
            bed = np.sum(parts, axis=0) / len(parts)
            return (bed / max(np.abs(bed).max(), 1e-9)).astype(np.float32)
        raise ValueError(kind)


def mix(speech: np.ndarray, bed: np.ndarray, snr_db: float) -> tuple[np.ndarray, float]:
    """Speech plus the bed at the requested SNR; returns the mix and the ratio actually reached."""
    scale = rms(speech) / max(rms(bed), 1e-9) / (10 ** (snr_db / 20))
    mixed = speech + bed * scale
    reached = 20 * np.log10(rms(speech) / max(rms(bed * scale), 1e-9))
    peak = float(np.abs(mixed).max())
    if peak > 0.95:  # scaling both keeps the ratio intact
        mixed = mixed * (0.95 / peak)
    return mixed.astype(np.float32), float(reached)


def score(heard: str, expected: str) -> dict:
    got, want = asr_zh.normalise(heard), asr_zh.normalise(expected)
    distance = asr_zh.edits(got, want)[0]
    folded_heard, folded_want = (
        asr_zh_numbers.normalise_numbers(heard),
        asr_zh_numbers.normalise_numbers(expected),
    )
    return {
        "ref_chars": len(want),
        "distance": distance,
        "folded_ref_chars": len(folded_want),
        "folded_distance": asr_zh.edits(folded_heard, folded_want)[0],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="both", choices=["0.6b", "1.7b", "both"])
    parser.add_argument("--clips", type=int, default=100)
    parser.add_argument("--kinds", default="white,street,babble,crowd")
    parser.add_argument("--snrs", default=",".join(str(int(s)) for s in SNRS))
    args = parser.parse_args()

    kinds = [k for k in args.kinds.split(",") if k]
    snrs = [float(s) for s in args.snrs.split(",") if s]
    clips = asr_zh.fleurs(args.clips)
    noise = Noise()
    os.makedirs(f"{OUT}/mixes", exist_ok=True)
    print(
        json.dumps(
            {
                "event": "start",
                "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "clips": len(clips),
                "kinds": kinds,
                "snrs": snrs,
            }
        ),
        flush=True,
    )

    # Build every mix once, then hand the same files to each model.
    cases = []
    for index, clip in enumerate(clips):
        speech = np.asarray(load_audio(clip["path"], sr=16000), dtype=np.float32)
        clean_path = f"{OUT}/mixes/{index:03d}-clean.wav"
        write_wav(clean_path, speech, 16000)
        cases.append(
            {
                "path": clean_path,
                "expected": clip["expected"],
                "kind": "clean",
                "snr": None,
                "clip": os.path.basename(clip["path"]),
                "seconds": round(len(speech) / 16000, 2),
            }
        )
        for kind in kinds:
            bed = noise.draw(kind, len(speech), index)
            for snr in snrs:
                mixed, reached = mix(speech, bed, snr)
                path = f"{OUT}/mixes/{index:03d}-{kind}-{int(snr)}.wav"
                write_wav(path, mixed, 16000)
                cases.append(
                    {
                        "path": path,
                        "expected": clip["expected"],
                        "kind": kind,
                        "snr": snr,
                        "measured_snr": round(reached, 1),
                        "clip": os.path.basename(clip["path"]),
                        "seconds": round(len(speech) / 16000, 2),
                    }
                )
        if (index + 1) % 20 == 0:
            print(json.dumps({"event": "mixed", "done": index + 1, "of": len(clips)}), flush=True)
    print(json.dumps({"event": "mixes_ready", "files": len(cases)}), flush=True)

    models = ["0.6b", "1.7b"] if args.model == "both" else [args.model]
    results = []
    for name in models:
        t0 = time.perf_counter()
        model = load_model(MODELS[name])
        load_s = time.perf_counter() - t0
        rows, audio_s, gen_s = [], 0.0, 0.0
        for case in cases:
            pcm = load_audio(case["path"], sr=16000)
            t1 = time.perf_counter()
            heard = model.generate(pcm, language="Chinese", max_tokens=256).text.strip()
            gen_s += time.perf_counter() - t1
            audio_s += len(pcm) / 16000
            rows.append(
                {
                    **{k: v for k, v in case.items() if k != "path"},
                    "heard": heard,
                    **score(heard, case["expected"]),
                }
            )
        tables = {}
        for kind in ["clean"] + kinds:
            for snr in [None] if kind == "clean" else snrs:
                part = [r for r in rows if r["kind"] == kind and r["snr"] == snr]
                chars = sum(r["ref_chars"] for r in part)
                folded = sum(r["folded_ref_chars"] for r in part)
                key = "clean" if kind == "clean" else f"{kind}@{int(snr)}"
                tables[key] = {
                    "n": len(part),
                    "cer": round(sum(r["distance"] for r in part) / max(chars, 1), 4),
                    "cer_folded": round(
                        sum(r["folded_distance"] for r in part) / max(folded, 1), 4
                    ),
                    "empty": sum(1 for r in part if not r["heard"]),
                }
        result = {
            "model": name,
            "load_s": round(load_s, 1),
            "audio_s": round(audio_s, 1),
            "gen_s": round(gen_s, 1),
            "rtf": round(gen_s / max(audio_s, 1e-9), 3),
            "cells": tables,
            "rows": rows,
        }
        print(json.dumps({"event": "model", "model": name, "cells": tables}), flush=True)
        results.append(result)
        del model

    stamp = time.strftime("%H%M%S", time.gmtime())
    path = f"{evidence('asr-zh')}/results/asr_noise-{stamp}.out"
    with open(path, "w") as fh:
        json.dump(
            {
                "clips": len(clips),
                "kinds": kinds,
                "snrs": snrs,
                "results": [{k: v for k, v in r.items() if k != "rows"} for r in results],
                "rows": {r["model"]: r["rows"] for r in results},
                "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2),
            },
            fh,
            ensure_ascii=False,
            indent=1,
        )
    print(
        json.dumps(
            {
                "event": "scored",
                "results": [{k: v for k, v in r.items() if k != "rows"} for r in results],
            }
        ),
        flush=True,
    )
    print(json.dumps({"event": "wrote", "path": path}), flush=True)
    print(
        json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )


if __name__ == "__main__":
    main()
