"""Measure local music generation: how fast ACE-Step 1.5 makes a full song, and whether it sings
the lyrics.

Three steps. The first two each run in their own interpreter, because the two stacks do not
share an environment; the third reads text only and needs pypinyin:

- gen (ACE-Step's own venv): take the first N Chinese and first N English songs from the
  repository's own examples/text2music set (caption, lyrics, bpm, key, metre, duration, all as
  the authors wrote them), generate each once with seed 42 on this machine, save the audio, and
  record wall time, the pipeline's own LM/DiT time split, and memory.
- transcribe (the mlx-audio tool venv): transcribe every song with Qwen3-ASR-1.7B, the
  recogniser this report already measured on speech, and keep the transcripts.
- rate (any interpreter with pypinyin, e.g. `uv run --no-project --with pypinyin==0.55.0`):
  compare each transcript with the lyrics it was asked to sing, one unit per Han character and
  per Latin word, vocables such as "oh" and "woah" dropped from both sides, pinyin-written
  lyrics compared syllable by syllable. The same transcript is also rated against the lyrics of
  a different song in the same language, which is what the error would be if the model had
  ignored the lyrics altogether. The first rating (score-212401.json) counted letters and kept
  vocables; it charged example_04 99% for singing its pinyin lyrics correctly in characters.

The lyric error is the combined error of singing and recognition. Nothing here separates them;
a song that sings every word but blurs them reads as worse than it is.

The examples, the model revision and the code commit are pinned; the result file records them.

Model work on the GPU, so each step runs through the host ticket.

Surveyed before writing (2026-12-11): tool-survey
"本机音乐生成评测：ACE-Step 批量生成带歌词的歌，再用 ASR 转写算歌词字错率与生成速度" found no
deployed skill, library skill or CLI covering it. ACE-Step's
own profile_inference.py times the stages but deletes the audio and does not score the lyrics.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import argparse
import glob
import json
import re
import resource
import subprocess
import time

from local_models.core.host import SWAP_STOP_MIB, pressure_level, swap_used_mib
from local_models.core.paths import derived, evidence, models, scripts

ROOT = evidence("music")
ACE = f"{ROOT}/ACE-Step-1.5"
WEIGHTS = models("music")
OUT = f"{ROOT}/out"
EXAMPLES = f"{ACE}/examples/text2music"
SEED = 42


def examples(per_language: int) -> list[dict]:
    """The first N zh and N en examples by example number, so the set is fixed and nameable."""

    def number(path: str) -> int:
        return int(re.search(r"(\d+)", os.path.basename(path)).group(1))

    chosen = []
    for language in ("zh", "en"):
        found = []
        for path in sorted(glob.glob(f"{EXAMPLES}/example_*.json"), key=number):
            with open(path) as fh:
                data = json.load(fh)
            if data.get("language") == language:
                found.append({"name": os.path.basename(path)[:-5], **data})
            if len(found) == per_language:
                break
        chosen.extend(found)
    return chosen


def sung_text(lyrics: str) -> str:
    """The lyrics without section tags such as [Verse 1]: the words a singer is asked to sing."""
    lines = [line for line in lyrics.splitlines() if not re.fullmatch(r"\s*\[[^\]]*\]\s*", line)]
    return "\n".join(lines)


# ---------------------------------------------------------------- gen


def append_row(path: str, row: dict) -> None:
    """Append one finished item to the run's JSONL side file, so a later failure keeps it."""
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_report(path: str, report: dict) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print(json.dumps({"event": "wrote", "path": path}), flush=True)


def generate(per_language: int, only: str | None) -> None:
    os.makedirs(OUT, exist_ok=True)
    cases = examples(per_language)
    if only:
        cases = [c for c in cases if c["name"] == only]
    if not cases:
        raise SystemExit(f"no example matches --only {only!r}" if only else "no examples found")
    with open(f"{WEIGHTS}/manifest.json") as fh:
        weights_revision = json.load(fh)["revision"]
    code_commit = subprocess.run(
        ["git", "-C", ACE, "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    os.environ.setdefault("ACESTEP_CHECKPOINTS_DIR", f"{WEIGHTS}/checkpoints")
    os.environ.setdefault("HF_HUB_OFFLINE", "1")  # the pinned weights are already here
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    # ACE-Step sizes the MLX VAE decode window from total memory: 2048 latent frames (about 82 s
    # of audio, float32) on this 128 GB machine. The one-song smoke run peaked at 34 GB of MLX
    # memory and pushed the host's swap past 32 GiB. 512 is the official setting for 17-36 GB
    # machines. The decode is overlap-discard tiled, so by design the window changes memory rather
    # than the audio; this could not be checked here, because the same seed does not reproduce
    # the same song even with the window unchanged (three renditions correlate at 0.11-0.13).
    os.environ.setdefault("ACESTEP_MLX_VAE_CHUNK", "512")
    # Keeps no intermediate tensors in the result and turns off automatic lyric timing and
    # scoring, neither of which this run uses.
    os.environ.setdefault("ACESTEP_SAVE_MEMORY", "1")
    import mlx.core as mx
    import soundfile
    import torch
    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music
    from acestep.llm_inference import LLMHandler

    print(
        json.dumps(
            {
                "event": "start",
                "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "cases": [c["name"] for c in cases],
            }
        ),
        flush=True,
    )

    t0 = time.perf_counter()
    dit = AceStepHandler()
    status, ok = dit.initialize_service(
        project_root=WEIGHTS, config_path="acestep-v15-turbo", device="mps"
    )
    if not ok:
        raise SystemExit(f"DiT init failed: {status}")
    lm = LLMHandler()
    status, ok = lm.initialize(
        checkpoint_dir=f"{WEIGHTS}/checkpoints",
        lm_model_path="acestep-5Hz-lm-1.7B",
        backend="mlx",
        device="mps",
        offload_to_cpu=False,
        dtype=None,
    )
    if not ok:
        raise SystemExit(f"LM init failed: {status}")
    load_s = time.perf_counter() - t0
    print(
        json.dumps(
            {
                "event": "loaded",
                "seconds": round(load_s, 1),
                "dit_device": str(dit.device),
                "lm_backend": lm.llm_backend,
            }
        ),
        flush=True,
    )

    def params_for(case: dict, duration: float | None = None) -> GenerationParams:
        return GenerationParams(
            caption=case["caption"],
            lyrics=case["lyrics"],
            bpm=case.get("bpm"),
            keyscale=case.get("keyscale", ""),
            timesignature=case.get("timesignature", ""),
            vocal_language=case["language"],
            duration=duration or case.get("duration", -1.0),
            thinking=bool(case.get("think", True)),
            inference_steps=8,
            seed=SEED,
        )

    config = GenerationConfig(
        batch_size=1, seeds=[SEED], use_random_seed=False, audio_format="flac"
    )

    # One short throwaway song so graph building and kernel compilation are not charged to song one.
    t0 = time.perf_counter()
    warm = generate_music(
        dit, lm, params_for(cases[0], duration=20), config, save_dir=f"{OUT}/warmup"
    )
    print(
        json.dumps(
            {"event": "warmup", "ok": warm.success, "seconds": round(time.perf_counter() - t0, 1)}
        ),
        flush=True,
    )

    stamp = time.strftime("%H%M%S", time.gmtime())
    rows_path = f"{OUT}/gen-{stamp}.rows.jsonl"
    rows = []
    mps_peak = 0
    for case in cases:
        mx.reset_peak_memory()
        save_dir = f"{OUT}/{case['name']}"
        t0 = time.perf_counter()
        result = generate_music(dit, lm, params_for(case), config, save_dir=save_dir)
        wall = time.perf_counter() - t0
        mps_peak = max(mps_peak, torch.mps.driver_allocated_memory())
        row = {
            "name": case["name"],
            "language": case["language"],
            "asked_s": case.get("duration"),
            "ok": result.success,
            "error": result.error,
            "wall_s": round(wall, 1),
            "mlx_peak_gb": round(mx.get_peak_memory() / 1e9, 2),
        }
        if result.success and result.audios:
            path = result.audios[0]["path"]
            info = soundfile.info(path)
            row.update(
                {
                    "path": path,
                    "audio_s": round(info.duration, 1),
                    "rtf": round(wall / info.duration, 3),
                }
            )
        costs = (result.extra_outputs or {}).get("time_costs") or {}
        row["time_costs"] = {
            k: round(v, 2) for k, v in costs.items() if isinstance(v, (int, float))
        }
        row["swap_used_mib_after"] = swap_used_mib()
        row["pressure_after"] = pressure_level()
        rows.append(row)
        append_row(rows_path, row)
        print(json.dumps({"event": "song", **row}, ensure_ascii=False), flush=True)
        # 32 GiB is the entry limit for new work, not a running safety line: at pressure level 2
        # the system is already compressing, so stop between songs there too and keep what exists.
        if (
            row["swap_used_mib_after"] is None
            or row["swap_used_mib_after"] >= SWAP_STOP_MIB
            or (row["pressure_after"] is not None and row["pressure_after"] >= 2)
        ):
            print(
                json.dumps(
                    {
                        "event": "stopped_for_swap",
                        "swap_used_mib": row["swap_used_mib_after"],
                        "pressure": row["pressure_after"],
                    }
                ),
                flush=True,
            )
            break

    report = {
        "code_commit": code_commit,
        "weights_revision": weights_revision,
        "dit": "acestep-v15-turbo",
        "lm": "acestep-5Hz-lm-1.7B",
        "steps": 8,
        "seed": SEED,
        "mlx_vae_chunk": os.environ["ACESTEP_MLX_VAE_CHUNK"],
        "save_memory": os.environ["ACESTEP_SAVE_MEMORY"],
        "dit_vae_chunk_in_use": getattr(dit, "mlx_vae_chunk_size", None),
        "load_s": round(load_s, 1),
        "mps_driver_allocated_after_song_max_gb": round(mps_peak / 1e9, 2),
        "rss_peak_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2),
        "rows": rows,
    }
    write_report(f"{OUT}/gen-{stamp}.json", report)
    print(
        json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}),
        flush=True,
    )


# ---------------------------------------------------------------- score


def transcribe(gen_path: str) -> None:
    """Qwen3-ASR-1.7B over every generated song; the transcripts are kept and rated separately."""
    sys.path.insert(0, scripts("speech-recognition"))
    import asr_zh
    from mlx_audio.stt.utils import load_audio, load_model

    path = derived(gen_path, "/gen-", "/transcripts-")
    rows_path = derived(gen_path, r"/gen-", "/transcripts-rows-").removesuffix(".json") + ".jsonl"
    with open(gen_path) as fh:
        report = json.load(fh)
    playable = [row for row in report["rows"] if row.get("path")]
    if not playable:
        raise SystemExit(f"no generated audio in {gen_path}")
    by_name = {c["name"]: c for c in examples(100)}
    model = load_model(asr_zh.MODELS["1.7b"])
    rows = []
    for row in playable:
        language = by_name[row["name"]]["language"]
        pcm = load_audio(row["path"], sr=16000)
        t0 = time.perf_counter()
        heard = model.generate(
            pcm, language="Chinese" if language == "zh" else "English", max_tokens=4096
        ).text.strip()
        rows.append(
            {
                "name": row["name"],
                "language": language,
                "asr_s": round(time.perf_counter() - t0, 1),
                "heard": heard,
            }
        )
        append_row(rows_path, rows[-1])
        print(json.dumps({k: v for k, v in rows[-1].items() if k != "heard"}), flush=True)
    with open(path, "w") as fh:
        json.dump(
            {"gen": gen_path, "asr": "qwen3-asr-1.7b-bf16", "rows": rows},
            fh,
            ensure_ascii=False,
            indent=1,
        )
    print(json.dumps({"event": "wrote", "path": path}), flush=True)


# ---------------------------------------------------------------- rate

# Sung syllables with no word in them. They are dropped from both sides, because a recogniser
# writes them inconsistently or not at all: example_25 has twelve lines of "Woah-oh-oh-oh-oh-oh"
# that the transcript leaves out while getting the Chinese verses right.
VOCABLE = re.compile(r"o+h*|wo+a*h*|who+a+|a+h+|o+o+h*|u+h+|m+|h+m+|la+|na+|ye+a+h*|hey+|ha+|whoo+")
HAN = r"\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"


def lexical_units(text: str, pinyin_tagged: bool, han_to_pinyin: bool) -> list[str]:
    """The units a lyric error is counted in: one per Han character, one per Latin word.

    pinyin_tagged: lines that start with ACE-Step's "[zh]" tag are pinyin with tone digits
    (example_04 writes its whole Chinese text this way); their syllables become the units, tone
    digits dropped. han_to_pinyin: Han characters are turned into toneless pinyin syllables so
    a transcript can be set against such lyrics. Numerals are folded to digits otherwise, as for
    the speech numbers in this report.
    """
    import unicodedata

    import asr_zh_numbers

    units = []
    for line in unicodedata.normalize("NFKC", text).lower().replace("\u2019", "'").splitlines():
        if pinyin_tagged and line.lstrip().startswith("[zh]"):
            line = re.sub(r"\[[^\]]*\]", " ", line)
            units.extend(re.sub(r"[1-5]$", "", t) for t in re.findall(r"[a-z]+[1-5]?", line))
            continue
        line = re.sub(r"\[[^\]]*\]", " ", line)  # inline tags such as [zh] or [Vocal ad-libs]
        for run in re.findall(f"[{HAN}]+|[a-z0-9']+", line):
            if re.match(f"[{HAN}]", run):
                if han_to_pinyin:
                    from pypinyin import lazy_pinyin

                    units.extend(lazy_pinyin(run))
                else:
                    units.extend(asr_zh_numbers.normalise_numbers(run))
            elif run.isdigit():
                units.extend(run)  # one unit per digit, as a folded numeral gives
            elif not VOCABLE.fullmatch(run.strip("'")):
                units.append(run.strip("'"))
    return [u for u in units if u]


def distance(heard: list[str], want: list[str]) -> int:
    previous = list(range(len(want) + 1))
    for h in heard:
        current = [previous[0] + 1]
        for j, w in enumerate(want, 1):
            current.append(min(current[j - 1] + 1, previous[j] + 1, previous[j - 1] + (h != w)))
        previous = current
    return previous[-1]


def rate(transcripts_path: str) -> None:
    """Lyric error per song from saved transcripts, with the other-song control alongside."""
    sys.path.insert(0, scripts("speech-recognition"))
    path = derived(transcripts_path, r"/(?:score|transcripts)-", "/rated-")
    with open(transcripts_path) as fh:
        record = json.load(fh)
    by_name = {c["name"]: c for c in examples(100)}
    rows = record["rows"]
    if not rows:
        raise SystemExit(f"no transcripts in {transcripts_path}")

    def reference(case: dict) -> tuple[list[str], bool]:
        tagged = any(line.lstrip().startswith("[zh]") for line in case["lyrics"].splitlines())
        # On a mixed lyric every Han character is compared as pinyin, so the reference must
        # convert them the same way the transcript is converted.
        return lexical_units(
            sung_text(case["lyrics"]), pinyin_tagged=tagged, han_to_pinyin=tagged
        ), tagged

    out = []
    for row in rows:
        case = by_name[row["name"]]
        want, tagged = reference(case)
        got = lexical_units(row["heard"], pinyin_tagged=False, han_to_pinyin=tagged)
        same_language = [
            r for r in rows if r["name"] != row["name"] and r["language"] == row["language"]
        ]
        other = by_name[same_language[0]["name"]] if same_language else None
        if other:
            other_want, other_tagged = reference(other)
            other_got = lexical_units(row["heard"], pinyin_tagged=False, han_to_pinyin=other_tagged)
        rated = {
            "name": row["name"],
            "language": row["language"],
            "pinyin": tagged,
            "ref_units": len(want),
            "heard_units": len(got),
            "error": round(distance(got, want) / max(len(want), 1), 4),
            "error_vs_other_song": round(
                distance(other_got, other_want) / max(len(other_want), 1), 4
            )
            if other
            else None,
        }
        out.append(rated)
        print(json.dumps(rated), flush=True)

    for language in ("zh", "en"):
        part = sorted(r["error"] for r in out if r["language"] == language)
        if part:
            control = [
                r["error_vs_other_song"]
                for r in out
                if r["language"] == language and r["error_vs_other_song"] is not None
            ]
            middle = (part[(len(part) - 1) // 2] + part[len(part) // 2]) / 2
            print(
                json.dumps(
                    {
                        "language": language,
                        "songs": len(part),
                        "mean": round(sum(part) / len(part), 4),
                        "median": round(middle, 4),
                        "worst": part[-1],
                        "control_mean": round(sum(control) / len(control), 4) if control else None,
                    }
                ),
                flush=True,
            )
    with open(path, "w") as fh:
        json.dump({"transcripts": transcripts_path, "rows": out}, fh, indent=1)
    print(json.dumps({"event": "wrote", "path": path}), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="step", required=True)
    g = sub.add_parser("gen")
    g.add_argument("--per-language", type=int, default=10)
    g.add_argument("--only", help="one example name, for a smoke run")
    t = sub.add_parser("transcribe")
    t.add_argument("gen_path")
    r = sub.add_parser("rate")
    r.add_argument(
        "transcripts_path",
        help="a transcripts-*.json, or the earlier score-*.json that carries them",
    )
    args = parser.parse_args()
    if args.step == "gen":
        generate(args.per_language, args.only)
    elif args.step == "transcribe":
        transcribe(args.gen_path)
    else:
        rate(args.transcripts_path)


if __name__ == "__main__":
    main()
