"""Rescore the forced aligner on the recordings the first run built.

The first run walked the aligner's items by counting expected units; on English
the aligner emitted 71 items for 75 expected, so that walk drifted and its
per-sentence errors are not usable. This run matches each sentence's first unit
by text instead, and prints every item so the missing ones can be seen.

Surveyed before writing (2026-12-10): no installed tool covers aligner scoring.
"""

from paths import evidence

import json
import resource
import time
import unicodedata

from mlx_audio.stt.utils import load_model

ALIGNER = "/Users/yheng/projects/ethos-film/build/runtime/tool-cache/narration-aligner"
OUT = evidence("align")

ZH = [
    "请把收货地址改成杭州市滨江区江南大道三百八十八号。",
    "这款耳机支持IP68防水，单次充电可以续航八个小时。",
    "我上周买的杯子到手就碎了，麻烦尽快给我退款。",
    "会议改到明天下午三点，地点还是十二楼的大会议室。",
    "如果你需要开发票，请在订单详情页填写公司名称和税号。",
]
EN = [
    "Please change the delivery address to 388 Jiangnan Avenue in Hangzhou.",
    "These headphones are water resistant to IP68 and last eight hours on one charge.",
    "The cup I bought last week arrived broken, so please refund it as soon as you can.",
    "The meeting moves to three o'clock tomorrow afternoon, still in the main room on floor twelve.",
    "If you need an invoice, fill in the company name and tax number on the order page.",
]
# Sentence starts in the joined recordings, known from the concatenation the first run made.
ZH_STARTS = [0.6, 5.92, 12.04, 16.08, 20.76]
EN_STARTS = [0.6, 6.56, 12.68, 18.88, 24.68]


def norm(text: str) -> str:
    return "".join(ch for ch in text.lower() if unicodedata.category(ch)[0] in ("L", "N"))


def first_unit(sentence: str) -> str:
    for ch in sentence:
        if ch.isalnum():
            return norm(ch if "一" <= ch <= "鿿" else sentence.split()[0])
    return ""


def score(aligner, wav, text, starts, sentences, lang):
    t0 = time.perf_counter()
    result = aligner.generate(audio=wav, text=text, language=lang)
    elapsed = time.perf_counter() - t0
    items = [{"text": i.text, "start": round(i.start_time, 3), "end": round(i.end_time, 3)} for i in result.items]

    found, at = [], 0
    for sentence, truth in zip(sentences, starts):
        target = first_unit(sentence)
        hit = None
        for k in range(at, len(items)):
            if norm(items[k]["text"]) == target:
                hit = k
                break
        if hit is None:
            found.append({"sentence": sentence[:12], "matched": False})
            continue
        at = hit + 1
        found.append(
            {
                "sentence": sentence[:12],
                "first_unit": items[hit]["text"],
                "truth_s": truth,
                "aligner_s": items[hit]["start"],
                "error_ms": round((items[hit]["start"] - truth) * 1000),
            }
        )
    errs = [abs(r["error_ms"]) for r in found if r.get("matched") is not False and "error_ms" in r]
    return {
        "language": lang,
        "align_s": round(elapsed, 2),
        "items": len(items),
        "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2),
        "per_sentence": found,
        "mean_abs_error_ms": round(sum(errs) / len(errs), 1) if errs else None,
        "max_abs_error_ms": max(errs) if errs else None,
        "all_items": items,
    }


def main():
    print(json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}), flush=True)
    t0 = time.perf_counter()
    aligner = load_model(ALIGNER)
    print(json.dumps({"event": "loaded", "seconds": round(time.perf_counter() - t0, 1)}), flush=True)

    # The recordings were joined without a separator in Chinese and with one in English,
    # as each language reads; the text handed to the aligner must say the same.
    reports = [
        score(aligner, f"{OUT}/zh.wav", "".join(ZH), ZH_STARTS, ZH, "Chinese"),
        score(aligner, f"{OUT}/en.wav", " ".join(EN), EN_STARTS, EN, "English"),
    ]
    print(json.dumps({"event": "reports", "reports": reports}, ensure_ascii=False), flush=True)
    print(json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}), flush=True)


if __name__ == "__main__":
    main()
