"""Measure local text-to-video generation: how long a clip takes, how much memory it holds, and
whether the clip shows what was asked.

Model: LTX-2.3 or LTX-2.5 22B, the distilled two-stage pipeline (half resolution, 2x latent
upsample, 3-step refine, no guidance), int8 weights from dgrauet/ltx-2.x-mlx-q8, through the
ltx-2-mlx command line (pure MLX). LTX-2.3 uses the Gemma 3 12B 4-bit text encoder; an LTX-2.5
pack carries its own Gemma-4 text tower. Everything is pinned and on disk; the run is offline.
Both generations use the same prompts, seed, frame count and sizes, so the two runs compare.

Three steps:

- gen (Python 3.10 or later; the ltx-2-mlx venv's own python is used): one ltx-2-mlx process per
  clip, under /usr/bin/time -l, so each clip's number includes model load, as a person running the
  command would see it. Six prompts at 768x512, 97 frames, 24 fps (about 4 s, with the model's own
  audio track), seed 42; then the first prompt again with the same seed, which says whether the
  output is reproducible; then the first prompt at 1280x704, which says how time grows with
  resolution. A watchdog reads swap every 5 s and kills the clip if swap in use reaches the host's
  32 GiB entry limit; the batch stops there and keeps what it has.
- judge (a Python with Pillow, e.g. the ltx-2-mlx venv; the local Ollama server must be free): four
  frames of each clip, as one 2x2 grid, go to the local Qwen4 vision model with three yes/no
  questions written for that prompt. The same questions are also put to the grid of a different
  clip, which is what a judge that says yes to everything would score.
- listen (the mlx-audio tool venv): the speech clip's own audio track through Qwen3-ASR-1.7B,
  to say whether the model spoke the line it was given.

Model work on the GPU, so each step runs through the host ticket.

Surveyed before writing (2026-12-11): tool-survey "本机文生视频评测：批量调用 ltx-2-mlx 生成短视频，
记录耗时与峰值内存，抽帧交给本地视觉模型按清单判定是否切题" found no deployed skill or CLI; the
market's ai-video-generation skill sends jobs to the inference.sh cloud and measures nothing.
ltx-2-mlx prints per-stage estimates but no batch timing, memory or prompt check.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import argparse
import base64
import io
import json
import re
import subprocess
import threading
import time
import urllib.request

from process_group import stop_group

from local_models.core.host import SWAP_STOP_MIB, pressure_level, swap_used_mib
from local_models.core.paths import derived, evidence, models, scripts

ROOT = evidence("video")
WEIGHTS = models("video")
CLI = f"{ROOT}/ltx-2-mlx/.venv/bin/ltx-2-mlx"
# pack -> (weights directory, text encoder directory or None for the pack's own)
PACKS = {
    "2.3": (f"{WEIGHTS}/ltx-2.3-mlx-q8", f"{WEIGHTS}/gemma-3-12b-it-4bit"),
    "2.5": (f"{WEIGHTS}/ltx-2.5-mlx-q8", None),
}
OUT = f"{ROOT}/out"
SEED = 42
OLLAMA = "http://127.0.0.1:11434"
JUDGE = "qwen4:35b-a3b-q4_K_M"

PROMPTS = [
    {
        "name": "ocean",
        "prompt": "Waves roll onto a sandy beach at sunset, white foam spreading across the wet "
        "sand. The camera pans slowly to the left. Warm golden light, gentle sound of the surf.",
        "questions": [
            "Is there sea water with waves?",
            "Is there a sandy beach?",
            "Is the light warm and golden, as at sunset?",
        ],
    },
    {
        "name": "dog",
        "prompt": "A golden retriever runs across a green lawn toward the camera, ears flapping, "
        "in bright afternoon sunlight. Birds sing in the background.",
        "questions": [
            "Is there a dog?",
            "Does the dog have golden or light-brown fur?",
            "Is the dog on green grass?",
        ],
    },
    {
        "name": "hutong",
        "prompt": "Early morning in a narrow Beijing hutong: grey brick walls, grey tiled roofs "
        "and red wooden doors. An old man rides a bicycle slowly down the lane away from the "
        "camera.",
        "questions": [
            "Are the walls made of grey brick?",
            "Is someone riding a bicycle?",
            "Are there red doors or traditional Chinese tiled roofs?",
        ],
    },
    {
        "name": "pour",
        "prompt": "Close-up of a clear drinking glass on a wooden table. Water is poured into it "
        "from a glass pitcher, splashing and forming bubbles. Soft light from a window.",
        "questions": [
            "Is there a drinking glass?",
            "Is water being poured or visible in the glass?",
            "Is the glass standing on a wooden table?",
        ],
    },
    {
        "name": "sign",
        "prompt": "At night, a red neon sign that reads OPEN glows in the window of a small cafe. "
        "Rain runs down the window glass. Quiet rain sounds.",
        "questions": [
            "Is there a glowing neon sign?",
            "Does the sign read exactly the word OPEN?",
            "Is it night outside?",
        ],
    },
    {
        "name": "speaker",
        "prompt": "A woman in a blue coat stands on a city sidewalk, looks into the camera and "
        'says: "Good morning, everyone." Cars pass slowly behind her.',
        "questions": [
            "Is there a woman facing the camera?",
            "Is she wearing a blue coat?",
            "Is she standing on a city street or sidewalk?",
        ],
        "speech": "Good morning, everyone.",
    },
]
RUNS = [{**p, "width": 768, "height": 512} for p in PROMPTS] + [
    {**PROMPTS[0], "name": "ocean-repeat", "width": 768, "height": 512},
    {**PROMPTS[0], "name": "ocean-hd", "width": 1280, "height": 704},
]


def utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ---------------------------------------------------------------- gen


def stop_reason(row: dict) -> str | None:
    """Why the batch stops after this clip, or None to go on."""
    if row["killed_for_swap"]:
        return row["kill_reason"] or "killed"
    if row["exit"] != 0:
        return "exit"
    if row["swap_used_mib_after"] is None:
        return "swap-unreadable"
    if row["swap_used_mib_after"] >= SWAP_STOP_MIB:
        return "swap"
    return None


def append_row(path: str, row: dict) -> None:
    with open(path, "a") as out:
        out.write(json.dumps(row, ensure_ascii=False) + "\n")


def run_clip(
    run: dict,
    frames: int,
    pack: str,
    image: str | None = None,
    mode: str = "distilled",
    low_ram: bool = False,
) -> dict:
    prefix = ("" if pack == "2.3" else "v25-") + ("" if frames == 97 else f"{frames}f-")
    if mode != "distilled":
        prefix = f"{mode}-{prefix}"
    if low_ram:
        prefix = f"lowram-{prefix}"
    if image:
        prefix = f"i2v-{prefix}"
    path = f"{OUT}/{prefix}{run['name']}.mp4"
    log = f"{OUT}/{prefix}{run['name']}.log"
    model_dir, gemma = PACKS[pack]
    command = [
        "/usr/bin/time",
        "-l",
        CLI,
        "generate",
        "--two-stage" if mode == "two-stage" else "--distilled",
        "--model",
        model_dir,
    ]
    if low_ram:
        command += ["--low-ram"]
    if gemma:
        command += ["--gemma", gemma]
    command += [
        "-p",
        run["prompt"],
        "-W",
        str(run["width"]),
        "-H",
        str(run["height"]),
        "-f",
        str(frames),
        "--frame-rate",
        "24",
        "-s",
        str(SEED),
    ]
    if image:
        command += ["--image", image, "0", "1.0"]
    command += ["-o", path]
    env = {
        **os.environ,
        "HF_HUB_OFFLINE": "1",
        # The decode budget defaults to half of memory (64 GB here). The ACE-Step run on this
        # host showed what a memory-sized default does to swap; 16 GB is plenty at 768x512.
        "LTX2_VAE_DECODE_BUDGET_GB": "16",
    }
    if os.path.exists(path):
        os.remove(path)
    swap_peak = [swap_used_mib() or 0.0]
    killed = [False]
    kill_reason = [""]
    t0 = time.perf_counter()
    stop = threading.Event()
    with open(log, "w") as fh:
        child = subprocess.Popen(
            command, stdout=fh, stderr=subprocess.STDOUT, env=env, start_new_session=True
        )

        def watch() -> None:
            while not stop.is_set() and child.poll() is None:
                used = swap_used_mib()
                level = pressure_level()
                if used is not None:
                    swap_peak[0] = max(swap_peak[0], used)
                # 32 GiB is the entry limit for new work; pressure 2 means the system is already
                # compressing and reclaiming, which is just as unsafe midway through a clip.
                if used is None:
                    reason = "swap-unreadable"
                elif used >= SWAP_STOP_MIB:
                    reason = "swap"
                elif level is not None and level >= 2:
                    reason = "pressure"
                else:
                    stop.wait(5)
                    continue
                if child.poll() is not None:
                    return
                # stop_group waits for the child and its group, so a child that ignores SIGTERM
                # still ends after the grace period instead of blocking child.wait() forever.
                if stop_group(child):
                    killed[0] = True
                    kill_reason[0] = reason
                return

        watcher = threading.Thread(target=watch, daemon=True)
        watcher.start()
        try:
            code = child.wait()
        finally:
            stop.set()
            stop_group(child)
            watcher.join()
    wall = time.perf_counter() - t0
    with open(log) as fh:
        text = fh.read()

    def field(label: str) -> int | None:
        found = re.search(rf"^\s*(\d+)\s+{label}\s*$", text, re.M)
        return int(found.group(1)) if found else None

    def gb(label: str) -> float | None:
        value = field(label)
        return round(value / 1e9, 2) if value is not None else None

    finished = code == 0 and not killed[0] and os.path.exists(path)
    row = {
        "name": run["name"],
        "width": run["width"],
        "height": run["height"],
        "frames": frames,
        "exit": code,
        "killed_for_swap": killed[0],
        "kill_reason": kill_reason[0],
        "wall_s": round(wall, 1),
        "peak_footprint_gb": gb("peak memory footprint"),
        "max_rss_gb": gb("maximum resident set size"),
        "swap_peak_mib": round(swap_peak[0], 1),
        "path": path if finished else None,
    }
    if row["path"]:
        probe = json.loads(
            subprocess.run(
                ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                capture_output=True,
                text=True,
            ).stdout
            or "{}"
        )
        streams = probe.get("streams", [])
        video = next((s for s in streams if s.get("codec_type") == "video"), {})
        row.update(
            {
                "duration_s": round(float(probe.get("format", {}).get("duration", 0)), 2),
                "video": f"{video.get('width')}x{video.get('height')} {video.get('r_frame_rate')} "
                f"{video.get('nb_frames')} frames",
                "audio_streams": sum(1 for s in streams if s.get("codec_type") == "audio"),
            }
        )
    return row


def generate(
    frames: int,
    only: str | None,
    pack: str,
    image: str | None = None,
    mode: str = "distilled",
    low_ram: bool = False,
) -> None:
    if frames < 1:
        raise SystemExit("--frames must be at least 1")
    runs = [r for r in RUNS if only is None or r["name"] == only]
    if not runs:
        raise SystemExit(f"unknown run {only!r}; choose from {[r['name'] for r in RUNS]}")
    with open(f"{WEIGHTS}/manifest.json") as fh:
        manifest = json.load(fh)
    pack_rev = manifest[f"ltx-{pack}-mlx-q8"]["revision"]
    gemma_rev = manifest["gemma-3-12b-it-4bit"]["revision"] if pack == "2.3" else "in-pack Gemma-4"
    os.makedirs(OUT, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    rows_path = f"{OUT}/gen-{stamp}.rows.jsonl"
    print(
        json.dumps(
            {
                "event": "start",
                "utc": utc(),
                "generation": pack,
                "mode": mode,
                "low_ram": low_ram,
                "image": image,
                "runs": [r["name"] for r in runs],
            }
        ),
        flush=True,
    )
    rows = []
    for run in runs:
        row = run_clip(run, frames, pack, image, mode, low_ram)
        row["swap_used_mib_after"] = swap_used_mib()
        rows.append(row)
        append_row(rows_path, row)
        print(json.dumps({"event": "clip", **row}), flush=True)
        reason = stop_reason(row)
        if reason:
            print(json.dumps({"event": "stopped", "reason": reason}), flush=True)
            break
    report = {
        "code_commit": subprocess.run(
            ["git", "-C", f"{ROOT}/ltx-2-mlx", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
        ).stdout.strip(),
        "generation": pack,
        "pack": pack_rev,
        "gemma": gemma_rev,
        "pipeline": mode,
        "seed": SEED,
        "rows": rows,
    }
    path = f"{OUT}/gen-{stamp}.json"
    with open(path, "w") as fh:
        json.dump(report, fh, indent=1)
    print(json.dumps({"event": "wrote", "path": path}), flush=True)
    print(json.dumps({"event": "end", "utc": utc()}), flush=True)


# ---------------------------------------------------------------- judge


def grid(path: str) -> str:
    """Four frames at 15/40/65/90% of the clip, as one 2x2 PNG, base64."""
    from PIL import Image

    duration = float(
        subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
            capture_output=True,
            text=True,
        ).stdout
    )
    tiles = []
    for share in (0.15, 0.40, 0.65, 0.90):
        png = subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-ss",
                f"{duration * share:.2f}",
                "-i",
                path,
                "-frames:v",
                "1",
                "-f",
                "image2pipe",
                "-vcodec",
                "png",
                "-",
            ],
            capture_output=True,
        ).stdout
        tiles.append(Image.open(io.BytesIO(png)).convert("RGB"))
    w, h = tiles[0].size
    sheet = Image.new("RGB", (w * 2, h * 2))
    for i, tile in enumerate(tiles):
        sheet.paste(tile, ((i % 2) * w, (i // 2) * h))
    sheet.thumbnail((1536, 1536))
    buffer = io.BytesIO()
    sheet.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()


def ask(image: str, question: str) -> str:
    body = {
        "model": JUDGE,
        "stream": False,
        "think": False,
        "options": {"temperature": 0, "num_predict": 8, "num_ctx": 8192},
        "prompt": "These are four frames from one short video, in reading order. Answer the "
        "question about the video with one word, yes or no.\nQuestion: " + question,
        "images": [image],
    }
    request = urllib.request.Request(
        OLLAMA + "/api/generate",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    reply = (
        (json.load(urllib.request.urlopen(request, timeout=600)).get("response") or "")
        .strip()
        .lower()
    )
    return "yes" if reply.startswith("yes") else "no" if reply.startswith("no") else reply


def judge(gen_path: str) -> None:
    path = derived(gen_path, "/gen-", "/judge-")
    with open(gen_path) as fh:
        report = json.load(fh)
    rows = [r for r in report["rows"] if r.get("path")]
    by_name = {r["name"]: r for r in RUNS}
    images = {r["name"]: grid(r["path"]) for r in rows}
    try:
        out = []
        for i, row in enumerate(rows):
            questions = by_name[row["name"]]["questions"]
            prefix = row["name"].split("-")[0]
            # The control is the next clip of a different prompt, in run order.
            other = next(
                (
                    rows[(i + k) % len(rows)]
                    for k in range(1, len(rows))
                    if rows[(i + k) % len(rows)]["name"].split("-")[0] != prefix
                ),
                None,
            )
            answers = [ask(images[row["name"]], q) for q in questions]
            control = [ask(images[other["name"]], q) for q in questions] if other else []
            out.append(
                {
                    "name": row["name"],
                    "questions": questions,
                    "answers": answers,
                    "control_clip": other["name"] if other else None,
                    "control_answers": control,
                }
            )
            print(json.dumps(out[-1]), flush=True)
        own = [a for r in out for a in r["answers"]]
        ctl = [a for r in out for a in r["control_answers"]]
        summary = {
            "yes_own": f"{own.count('yes')}/{len(own)}",
            "yes_control": f"{ctl.count('yes')}/{len(ctl)}",
        }
        print(json.dumps(summary), flush=True)
    finally:
        # Unload the judge now rather than after Ollama's idle timeout, so the ticket's end frees
        # the memory; a failed unload must not discard the answers.
        unload = urllib.request.Request(
            OLLAMA + "/api/generate",
            data=json.dumps({"model": JUDGE, "keep_alive": 0}).encode(),
            headers={"Content-Type": "application/json"},
        )
        try:
            urllib.request.urlopen(unload, timeout=60).read()
        except OSError:
            pass
    with open(path, "w") as fh:
        json.dump({"gen": gen_path, "judge": JUDGE, "rows": out, "summary": summary}, fh, indent=1)
    print(json.dumps({"event": "wrote", "path": path}), flush=True)


# ---------------------------------------------------------------- listen


def listen(gen_path: str) -> None:
    path = derived(gen_path, "/gen-", "/listen-")
    sys.path.insert(0, scripts("speech-recognition"))
    import asr_zh
    import numpy as np
    from mlx_audio.stt.utils import load_model

    with open(gen_path) as fh:
        report = json.load(fh)
    model = load_model(asr_zh.MODELS["1.7b"])
    out = []
    for row in report["rows"]:
        line = next((r.get("speech") for r in RUNS if r["name"] == row["name"]), None)
        if not line or not row.get("path"):
            continue
        raw = subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                row["path"],
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-f",
                "f32le",
                "-",
            ],
            capture_output=True,
        ).stdout
        pcm = np.frombuffer(raw, dtype=np.float32)
        no_audio = pcm.size == 0
        heard = (
            "" if no_audio else model.generate(pcm, language="English", max_tokens=128).text.strip()
        )
        want = re.findall(r"[a-z']+", line.lower())
        got = re.findall(r"[a-z']+", heard.lower())
        out.append(
            {
                "name": row["name"],
                "asked": line,
                "heard": heard,
                "rms": round(float(np.sqrt((pcm**2).mean())) if pcm.size else 0.0, 4),
                "all_words_heard": (not no_audio) and all(w in got for w in want),
                "no_audio": no_audio,
            }
        )
        print(json.dumps(out[-1]), flush=True)
    with open(path, "w") as fh:
        json.dump({"gen": gen_path, "asr": "qwen3-asr-1.7b-bf16", "rows": out}, fh, indent=1)
    print(json.dumps({"event": "wrote", "path": path}), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="step", required=True)
    g = sub.add_parser("gen")
    g.add_argument("--frames", type=int, default=97)
    g.add_argument("--only")
    g.add_argument("--model", choices=["2.3", "2.5"], default="2.3")
    g.add_argument("--image")
    g.add_argument("--pipeline", choices=["distilled", "two-stage"], default="distilled")
    g.add_argument("--low-ram", action="store_true")
    j = sub.add_parser("judge")
    j.add_argument("gen_path")
    li = sub.add_parser("listen")
    li.add_argument("gen_path")
    args = parser.parse_args()
    if args.step == "gen":
        generate(args.frames, args.only, args.model, args.image, args.pipeline, args.low_ram)
    elif args.step == "judge":
        judge(args.gen_path)
    else:
        listen(args.gen_path)


if __name__ == "__main__":
    main()
