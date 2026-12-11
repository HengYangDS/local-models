import glob, os, re, sys, time
import numpy as np
from mlx_audio.stt.utils import load_model

ASR = "mlx-community/Qwen3-ASR-0.6B-bf16"
SENTENCES = [
 "请把收货地址改成杭州市滨江区江南大道三百八十八号。",
 "这款耳机支持IP68防水，单次充电可以续航八个小时。",
 "我上周买的杯子到手就碎了，麻烦尽快给我退款。",
 "会议改到明天下午三点，地点还是十二楼的大会议室。",
 "如果你需要开发票，请在订单详情页填写公司名称和税号。",
]
def norm(s): return re.sub(r"[，。！？、；：\"'（）\s,.!?;:]", "", s).lower()
def cer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    d = np.zeros((len(r)+1, len(h)+1), dtype=np.int32)
    d[:,0] = range(len(r)+1); d[0,:] = range(len(h)+1)
    for i in range(1,len(r)+1):
        for j in range(1,len(h)+1):
            d[i,j] = min(d[i-1,j]+1, d[i,j-1]+1, d[i-1,j-1]+(r[i-1]!=h[j-1]))
    return d[len(r),len(h)]/max(1,len(r))

asr = load_model(ASR)
sets = [("clean", sorted(glob.glob("tts/eval_*.wav")))]
for name in ("snr20","snr10","snr5"):
    sets.append((name, sorted(glob.glob(f"noisy/{name}_eval_*.wav"))))

for name, files in sets:
    tot_c = tot_n = 0; bad = []
    for f, ref in zip(files, SENTENCES):
        out = asr.generate(audio=f, language="zh").text.strip()
        c = cer(ref, out); tot_c += c*len(norm(ref)); tot_n += len(norm(ref))
        if c > 0.02: bad.append((os.path.basename(f), round(c,3), out[:60]))
    print(f"{name}: CER={tot_c/tot_n:.2%}  over {tot_n} chars")
    for b in bad: print("   diff:", b)
