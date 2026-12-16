import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import re
import sys
import time

import numpy as np
from mlx_audio.audio_io import write as write_wav
from mlx_audio.stt.utils import load_model as load_asr
from mlx_audio.tts.utils import load_model as load_tts

from local_models.core.paths import evidence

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


def norm(s):
    s = re.sub(r"[，。！？、；：\"'（）\s,.!?;:]", "", s)
    return s.lower()


def cer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    d = np.zeros((len(r) + 1, len(h) + 1), dtype=np.int32)
    d[:, 0] = range(len(r) + 1)
    d[0, :] = range(len(h) + 1)
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i, j] = min(
                d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (r[i - 1] != h[j - 1])
            )
    return d[len(r), len(h)] / max(1, len(r))


t0 = time.perf_counter()
tts = load_tts(TTS_MODEL)
print(f"TTS load {time.perf_counter() - t0:.1f}s")

paths, durs = [], []
for i, text in enumerate(SENTENCES, 1):
    t = time.perf_counter()
    chunks = list(tts.generate(text=text, lang_code="zh", verbose=False))
    gen = time.perf_counter() - t
    audio = np.concatenate([np.array(c.audio).reshape(-1) for c in chunks])
    sr = chunks[0].sample_rate
    dur = len(audio) / sr
    p = f"{OUT}/eval_{i}.wav"
    write_wav(p, audio, sr)
    paths.append(p)
    durs.append(dur)
    print(f"TTS {i}: {gen:.2f}s for {dur:.2f}s audio  RTF={gen / dur:.2f}  chars={len(text)}")

t0 = time.perf_counter()
asr = load_asr(ASR_MODEL)
print(f"ASR load {time.perf_counter() - t0:.1f}s")

total_c = total_n = 0
for i, (p, dur, ref) in enumerate(zip(paths, durs, SENTENCES, strict=False), 1):
    t = time.perf_counter()
    out = asr.generate(audio=p, language="zh")
    el = time.perf_counter() - t
    hyp = out.text.strip()
    c = cer(ref, hyp)
    total_c += c * len(norm(ref))
    total_n += len(norm(ref))
    print(f"ASR {i}: {el:.2f}s RTF={el / dur:.2f} CER={c:.2%}")
    print(f"   ref: {ref}")
    print(f"   hyp: {hyp}")
print(f"overall CER = {total_c / total_n:.2%} over {total_n} chars")
