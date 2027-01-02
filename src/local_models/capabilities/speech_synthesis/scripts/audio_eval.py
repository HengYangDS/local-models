import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import argparse
import json
import re
import resource
import time

import mlx.core as mx
import numpy as np
from mlx_audio.audio_io import write as write_wav
from mlx_audio.stt.utils import load_model as load_asr
from mlx_audio.tts.utils import load_model as load_tts

from local_models.core import fixtures, screen
from local_models.core.paths import FIXTURES, evidence

TTS_MODEL = "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16"
ASR_MODEL = "mlx-community/Qwen3-ASR-0.6B-bf16"
OUT = evidence("tts")

SENTENCES = [
    "请把收货地址改成杭州市滨江区江南大道三百八十八号。",
    "这款耳机支持IP68防水，单次充电可以续航八个小时。",
    "我上周买的杯子到手就碎了，麻烦尽快给我退款。",
    "会议改到明天下午三点，地点还是十二楼的大会议室。",
    "如果你需要开发票，请在订单详情页填写公司名称和税号。",
]


parser = argparse.ArgumentParser()
parser.add_argument(
    "--clone",
    action="store_true",
    help="speak the sentences in the voice of the fixture's FLEURS reference clip",
)
args = parser.parse_args()
clone_ref = {}
if args.clone:
    spec = fixtures.load("tts/clone-reference")
    clone_ref = {
        "ref_audio": str(FIXTURES / "tts" / "clone-reference.wav"),
        "ref_text": spec["text"],
    }


def norm(s):
    s = re.sub(r"[，。！？、；：\"'（）\s,.!?;:]", "", s)
    return s.lower()


def cer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    previous = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        current = [i]
        for j in range(1, len(h) + 1):
            current.append(
                min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (r[i - 1] != h[j - 1]))
            )
        previous = current
    return previous[-1] / max(1, len(r))


os.makedirs(OUT, exist_ok=True)
stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
rows_path = f"{OUT}/audio_eval-{stamp}.rows.jsonl"
rows = []


def append_row(row):
    with open(rows_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    rows.append(row)


t0 = time.perf_counter()
tts = load_tts(TTS_MODEL)
screen.info(f"TTS load {time.perf_counter() - t0:.1f}s")

paths, durs = [], []
for i, text in enumerate(SENTENCES, 1):
    t = time.perf_counter()
    chunks = list(tts.generate(text=text, lang_code="chinese", verbose=False, **clone_ref))
    gen = time.perf_counter() - t
    audio = np.concatenate([np.array(c.audio).reshape(-1) for c in chunks])
    sr = chunks[0].sample_rate
    dur = len(audio) / sr
    p = f"{OUT}/eval_{i}.wav"
    write_wav(p, audio, sr)
    paths.append(p)
    durs.append(dur)
    append_row(
        {
            "part": "tts",
            "i": i,
            "clone": args.clone,
            "gen_s": round(gen, 2),
            "dur_s": round(dur, 2),
            "path": p,
        }
    )
    screen.info(f"TTS {i}: {gen:.2f}s for {dur:.2f}s audio  RTF={gen / dur:.2f}  chars={len(text)}")

t0 = time.perf_counter()
asr = load_asr(ASR_MODEL)
screen.info(f"ASR load {time.perf_counter() - t0:.1f}s")

for i, (p, dur, ref) in enumerate(zip(paths, durs, SENTENCES, strict=False), 1):
    t = time.perf_counter()
    out = asr.generate(audio=p, language="zh")
    el = time.perf_counter() - t
    hyp = out.text.strip()
    c = cer(ref, hyp)
    append_row(
        {
            "part": "asr",
            "i": i,
            "seconds": round(el, 2),
            "cer": round(c, 4),
            "chars": len(norm(ref)),
            "ref": ref,
            "hyp": hyp,
        }
    )
    screen.info(f"ASR {i}: {el:.2f}s RTF={el / dur:.2f} CER={c:.2%}")
    screen.info(f"   ref: {ref}")
    screen.info(f"   hyp: {hyp}")
total_c = sum(r["cer"] * r["chars"] for r in rows if r["part"] == "asr")
total_n = sum(r["chars"] for r in rows if r["part"] == "asr")
if not total_n:
    raise SystemExit("no ASR result was scored")
screen.info(f"overall CER = {total_c / total_n:.2%} over {total_n} chars")
mlx_peak = round(mx.get_peak_memory() / 1e9, 2)
peak_rss = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2)
append_row(
    {"part": "memory", "clone": args.clone, "mlx_peak_gb": mlx_peak, "peak_rss_gb": peak_rss}
)
screen.info(f"mlx peak {mlx_peak:.2f} GB  peak rss {peak_rss:.2f} GB")
