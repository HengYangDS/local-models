"""Measure whether one embedding model can retrieve across text, images and sound on this machine.

Every earlier retrieval number on this host came from a text embedder: Qwen3-Embedding, scored on
a 20-passage Chinese set and a 202-passage set with near-miss distractors. This run asks the
question those cannot: can a single 740M model put a picture, a sound and a sentence in one
space well enough to search across them?

Model: EmbeddingGemma 2, the MLX 4-bit build (mlx-community/embeddinggemma-2-4bit, pinned
revision). 740M parameters, 768-dimensional output, text / vision / audio towers.

Three tasks, each with a ground truth this machine already had:

- sound -> text. ESC-50, ten clips from each of its 50 classes, candidates are the 50 class
  names. Asked twice, once in English and once in Chinese, because the model's Chinese is the
  part a Chinese build would depend on.
- picture -> text. Flickr8k, 500 images, candidates are those images' 2500 captions; a hit is
  any caption that belongs to the image.
- text -> text. The 20-passage Chinese set used for Qwen3-Embedding, so the two models sit on
  one corpus.

Text is embedded as the model card prescribes ("task: search result | query: ..." for a query,
"title: none | text: ..." for a document). Sound and pictures carry no prefix, since there is no
query side to them.

Model work on the GPU, so it runs through the host ticket.

Surveyed before writing (2026-12-11): tool-survey "多模态向量检索评测（音频、图像、文本）" found no
installed skill, library skill or CLI covering it.
"""

from paths import BENCH, evidence
import argparse
import ast
import csv
import json
import os
import resource
import tarfile
import time

import mlx.core as mx
import numpy as np
from mlx_audio.stt.utils import load_audio
from mlx_vlm.embedding_loader import load_embedding_model
from mlx_vlm.utils import get_model_path
from PIL import Image
from transformers import AutoFeatureExtractor, AutoImageProcessor, AutoTokenizer

MODEL = "mlx-community/embeddinggemma-2-4bit"
ESC = evidence("audio") + "/env/ESC-50-master"
FLICKR = evidence("mmembed") + "/flickr8k"
OUT = evidence("mmembed") + "/results"

EN_NAMES = {
    "dog": "a dog barking", "rain": "rain falling", "cat": "a cat meowing",
    "car_horn": "a car horn honking", "chirping_birds": "birds chirping", "wind": "wind blowing",
    "thunderstorm": "a thunderstorm", "clock_tick": "a clock ticking", "footsteps": "footsteps",
    "laughing": "people laughing", "clapping": "people clapping", "siren": "a siren wailing",
    "rooster": "a rooster crowing", "crying_baby": "a baby crying", "door_wood_knock": "a knock on a door",
    "helicopter": "a helicopter", "chainsaw": "a chainsaw", "church_bells": "church bells ringing",
    "drinking_sipping": "someone sipping a drink", "engine": "an engine running",
    "fireworks": "fireworks", "glass_breaking": "glass breaking", "hand_saw": "a hand saw",
    "insects": "insects buzzing", "keyboard_typing": "typing on a keyboard", "mouse_click": "a mouse button clicking",
    "pig": "a pig grunting", "pouring_water": "water pouring", "sea_waves": "sea waves",
    "sheep": "a sheep bleating", "snoring": "someone snoring", "toilet_flush": "a toilet flushing",
    "train": "a train", "vacuum_cleaner": "a vacuum cleaner", "washing_machine": "a washing machine",
    "water_drops": "water dripping", "crackling_fire": "a crackling fire", "crickets": "crickets chirping",
    "crow": "a crow cawing", "frog": "a frog croaking", "hen": "a hen clucking", "sneezing": "someone sneezing",
    "brushing_teeth": "brushing teeth", "can_opening": "opening a can", "clock_alarm": "a clock alarm",
    "door_wood_creaks": "a wooden door creaking",
    "airplane": "an airplane flying over",
    "breathing": "someone breathing", "coughing": "someone coughing", "cow": "a cow mooing",
}
ZH_NAMES = {
    "dog": "狗叫声", "rain": "雨声", "cat": "猫叫声", "car_horn": "汽车喇叭声",
    "chirping_birds": "鸟鸣声", "wind": "风声", "thunderstorm": "雷声", "clock_tick": "钟表滴答声",
    "footsteps": "脚步声", "laughing": "笑声", "clapping": "鼓掌声", "siren": "警报声",
    "rooster": "公鸡打鸣", "crying_baby": "婴儿哭声", "door_wood_knock": "敲门声", "helicopter": "直升机声",
    "chainsaw": "电锯声", "church_bells": "教堂钟声", "drinking_sipping": "喝水的声音", "engine": "引擎声",
    "fireworks": "烟花声", "glass_breaking": "玻璃破碎声", "hand_saw": "手锯声",
    "insects": "昆虫的嗡嗡声", "keyboard_typing": "敲键盘的声音", "mouse_click": "鼠标点击声",
    "pig": "猪叫声", "pouring_water": "倒水的声音", "sea_waves": "海浪声", "sheep": "羊叫声",
    "snoring": "打鼾声", "toilet_flush": "冲马桶的声音", "train": "火车声", "vacuum_cleaner": "吸尘器声",
    "washing_machine": "洗衣机声", "water_drops": "水滴声", "crackling_fire": "柴火燃烧声",
    "crickets": "蟋蟀叫声", "crow": "乌鸦叫声", "frog": "青蛙叫声", "hen": "母鸡叫声",
    "sneezing": "打喷嚏的声音", "brushing_teeth": "刷牙的声音", "can_opening": "开罐头的声音",
    "clock_alarm": "闹钟声", "door_wood_creaks": "木门吱呀的声音", 
    "airplane": "飞机飞过的声音",
    "breathing": "呼吸声", "coughing": "咳嗽声", "cow": "牛叫声",
}

# The Chinese text set from the earlier text-embedding run, unchanged, so the two models compare.
PASSAGES = [
 "顺丰快递单号 SF1234567890 显示包裹已到达杭州转运中心，预计明天下午派送。",
 "退货需要在签收后七天内申请，商品保持完好，运费由买家承担。",
 "增值税专用发票需要提供公司名称、税号和开户行信息，三个工作日内开具。",
 "这款耳机支持 IP68 防水，单次充电续航八小时，充电盒可再提供二十四小时。",
 "账号被冻结通常是因为异地登录，可通过手机验证码自助解冻。",
 "混合专家模型在每次推理时只激活少数专家，因此总参数量大但计算量小。",
 "周末的西湖游客很多，建议早上七点前到断桥，人少光线也好。",
 "这份合同约定违约金为合同总额的百分之二十，超过部分不受法律支持。",
 "宝宝的辅食建议六个月以后添加，先从强化铁的米粉开始。",
 "股票的回撤是指从最高点下跌的幅度，用来衡量策略的风险。",
 "公司年会定在十二月二十日晚上六点，地点是滨江酒店三楼宴会厅。",
 "如果收到破损商品，请在四十八小时内上传照片并申请售后。",
 "电子发票可以在订单详情页自行下载，也可以发送到指定邮箱。",
 "修改收货地址只能在发货前操作，发货后需要联系快递员改派。",
 "投诉处理时限为三个工作日，超时未解决可以升级到平台客服。",
 "验证码收不到时，先检查短信拦截记录，再尝试语音验证码。",
 "Python 的列表推导式比 for 循环追加更快，也更易读。",
 "跑步时心率控制在最大心率的六成到七成，属于有氧区间。",
 "这家店的双拼饭分量足，中午十二点前不用排队。",
 "模型量化会把权重从十六位压到四位，显存占用降到约三分之一。",
]
QUERIES = [
 ("我的包裹现在到哪儿了", 0), ("东西不想要了怎么退钱", 1), ("开公司抬头的发票要什么资料", 2),
 ("耳机能戴着游泳吗", 3), ("登录不上提示账号异常怎么办", 4), ("为什么大模型参数多但跑得快", 5),
 ("杭州哪里适合早上去逛", 6), ("违约金最多能约定多少", 7), ("几个月的宝宝可以吃米粉", 8),
 ("怎么衡量基金跌得狠不狠", 9), ("年会在哪里办", 10), ("收到的东西碎了找谁", 11),
 ("报销用的凭证去哪拿", 12), ("还没发货能改地址吗", 13), ("投诉多久给回复", 14),
 ("收不到短信验证码", 15), ("列表推导和 for 循环哪个快", 16), ("跑步心率多少算有氧", 17),
 ("中午去哪吃饭不用排队", 18), ("四位量化省多少显存", 19),
]

QUERY_PREFIX = "task: search result | query: "
DOC_PREFIX = "title: none | text: "


def recall(scores: np.ndarray, correct: np.ndarray) -> dict:
    """scores is (queries, candidates); correct[i] is the index that answers query i."""
    order = np.argsort(-scores, axis=1)
    ranks = np.array([int(np.where(order[i] == correct[i])[0][0]) + 1 for i in range(len(correct))])
    return {"n": len(correct), "recall@1": round(float((ranks <= 1).mean()), 3),
            "recall@5": round(float((ranks <= 5).mean()), 3),
            "median_rank": int(np.median(ranks))}


class Embedder:
    def __init__(self, model: str = MODEL):
        self.name = model
        self.path = get_model_path(model)
        t0 = time.perf_counter()
        self.model = load_embedding_model(self.path)
        self.tok = AutoTokenizer.from_pretrained(self.path)
        self.fe = AutoFeatureExtractor.from_pretrained(self.path)
        self.ip = AutoImageProcessor.from_pretrained(self.path)
        self.load_s = round(time.perf_counter() - t0, 1)
        self.audio_tokens = None
        self.image_tokens = None

    def text(self, texts: list[str], batch: int = 16) -> np.ndarray:
        out = []
        for start in range(0, len(texts), batch):
            chunk = texts[start:start + batch]
            enc = self.tok(chunk, padding=True, return_tensors="np")
            emb = self.model(input_ids=mx.array(enc["input_ids"]),
                             attention_mask=mx.array(enc["attention_mask"])).text_embeds
            out.append(np.array(emb))
        return np.concatenate(out)

    def _special(self, name: str, token: str) -> int:
        """The token id, from the attribute when the tokenizer sets one and from the string otherwise."""
        value = getattr(self.tok, name, None)
        return int(value) if isinstance(value, int) else self.tok.convert_tokens_to_ids(token)

    def _audio_ids(self, n: int) -> tuple[list[int], list[int]]:
        ids = ([self._special("boa_token_id", "<|audio>")] + [self.tok.audio_token_id] * n
               + [self._special("eoa_token_id", "<audio|>")])
        return ids, [1] * len(ids)

    def audio(self, wavs: list[np.ndarray], batch: int = 8) -> np.ndarray:
        out = []
        for start in range(0, len(wavs), batch):
            chunk = wavs[start:start + batch]
            feats = self.fe(chunk, sampling_rate=16000, return_tensors="np", return_attention_mask=True)
            features = mx.array(feats["input_features"])
            feats_mask = mx.array(feats["input_features_mask"])
            if self.audio_tokens is None:
                # Ask the encoder once how many tokens one clip becomes, rather than assume it.
                n = int(self.model.get_audio_features(features[:1], feats_mask[:1]).shape[0])
                self.audio_tokens = n
            ids, mask = self._audio_ids(self.audio_tokens)
            ids = np.array(ids)[None, :].repeat(len(chunk), 0)
            mask = np.array(mask)[None, :].repeat(len(chunk), 0)
            emb = self.model(input_ids=mx.array(ids), attention_mask=mx.array(mask),
                             input_features=features, input_features_mask=feats_mask).text_embeds
            out.append(np.array(emb))
        return np.concatenate(out)

    def image(self, images: list[Image.Image]) -> np.ndarray:
        """One picture per forward pass: each picture becomes its own number of soft tokens."""
        out = []
        for image in images:
            proc = self.ip([image], return_tensors="np")
            pixel = mx.array(proc["pixel_values"])
            position = mx.array(proc["image_position_ids"])
            n = int(self.model.get_image_features(pixel, position).shape[0])
            ids = ([self._special("boi_token_id", "<|image>")] + [self.tok.image_token_id] * n
                   + [self._special("eoi_token_id", "<image|>")])
            ids = np.array(ids)[None, :]
            emb = self.model(input_ids=mx.array(ids), attention_mask=mx.array(np.ones_like(ids)),
                             pixel_values=pixel, image_position_ids=position).text_embeds
            out.append(np.array(emb)[0])
        return np.stack(out)


def esc_cases(per_class: int) -> list[dict]:
    rows = list(csv.DictReader(open(f"{ESC}/meta/esc50.csv")))
    by_class: dict[str, list[str]] = {}
    for row in rows:
        by_class.setdefault(row["category"], []).append(row["filename"])
    cases = []
    for category in sorted(by_class):
        files = sorted(by_class[category])
        step = max(1, len(files) // per_class)
        for name in files[::step][:per_class]:
            cases.append({"path": f"{ESC}/audio/{name}", "category": category})
    return cases


def flickr_cases(limit: int) -> list[dict]:
    """(image, its captions) from the webdataset shards, in shard order."""
    cases = []
    for shard in sorted(f for f in os.listdir(FLICKR) if f.endswith(".tar")):
        with tarfile.open(f"{FLICKR}/{shard}") as tar:
            names = sorted(n for n in tar.getnames() if n.endswith(".jpg"))
            for name in names:
                captions = [c.strip() for c in
                            tar.extractfile(name[:-4] + ".txt").read().decode("utf-8").splitlines() if c.strip()]
                if not captions:
                    continue
                data = tar.extractfile(name)
                image = Image.open(data).convert("RGB")
                cases.append({"image": image, "captions": captions, "name": name})
                if limit and len(cases) >= limit:
                    return cases
    return cases


def hard_set() -> tuple[list[str], list[str], list[int]]:
    """The 202-passage set the text embedder was measured on: 20 answers plus 182 near misses."""
    tree = ast.parse(open(BENCH / "retr_hard.py").read())
    distract = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "DISTRACT":
            distract = ast.literal_eval(node.value)
    docs = list(PASSAGES) + distract
    queries = [q for q, _ in QUERIES]
    correct = [i for _, i in QUERIES]
    return docs, queries, correct


def rank_report(emb_q: np.ndarray, emb_c: np.ndarray, correct: np.ndarray) -> dict:
    scores = emb_q @ emb_c.T  # both sides are unit length, so this is cosine similarity
    return recall(scores, correct)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true", help="two clips, two pictures, two queries")
    parser.add_argument("--per-class", type=int, default=10)
    parser.add_argument("--images", type=int, default=500)
    parser.add_argument("--hard-only", action="store_true",
                        help="score only the 202-passage Chinese set, then stop")
    parser.add_argument("--model", default=MODEL, help="HF repo or local path of the embedding model")
    parser.add_argument("--audio-only", action="store_true", help="score the sound task only")
    args = parser.parse_args()

    os.makedirs(OUT, exist_ok=True)
    print(json.dumps({"event": "start", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                      "smoke": args.smoke}), flush=True)
    e = Embedder(args.model)
    print(json.dumps({"event": "loaded", "seconds": e.load_s,
                      "mlx_peak_gb": round(mx.get_peak_memory() / 1e9, 2)}), flush=True)

    if args.hard_only:
        docs, queries, correct = hard_set()
        emb_c = e.text([DOC_PREFIX + d for d in docs], batch=32)
        emb_q = e.text([QUERY_PREFIX + q for q in queries], batch=32)
        r_hard = rank_report(emb_q, emb_c, np.array(correct))
        print(json.dumps({"event": "text_hard", "docs": len(docs), **r_hard}), flush=True)
        stamp = time.strftime("%H%M%S", time.gmtime())
        path = f"{OUT}/mmembed-hard-{stamp}.out"
        with open(path, "w") as fh:
            json.dump({"model": args.model, "docs": len(docs), **r_hard,
                       "mlx_peak_gb": round(mx.get_peak_memory() / 1e9, 2)}, fh, ensure_ascii=False, indent=1)
        print(json.dumps({"event": "wrote", "path": path}), flush=True)
        print(json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}), flush=True)
        return

    cases = esc_cases(2 if args.smoke else args.per_class)
    wavs = [np.asarray(load_audio(c["path"], sr=16000), dtype=np.float32) for c in cases]
    audio_emb = e.audio(wavs)
    print(json.dumps({"event": "audio", "n": len(cases), "tokens": e.audio_tokens}), flush=True)

    categories = sorted({c["category"] for c in cases})
    index = {c: i for i, c in enumerate(categories)}
    correct = np.array([index[c["category"]] for c in cases])
    r_audio = {}
    audio_rows = []
    for lang, table in (("en", EN_NAMES), ("zh", ZH_NAMES)):
        for form, wrap in (("doc", lambda name: DOC_PREFIX + name), ("plain", lambda name: name)):
            text_emb = e.text([wrap(table[c]) for c in categories])
            scores = audio_emb @ text_emb.T
            order = np.argsort(-scores, axis=1)
            key = f"{lang}_{form}"
            r_audio[key] = recall(scores, correct)
            print(json.dumps({"event": "audio_text", "lang": lang, "form": form,
                              **r_audio[key]}), flush=True)
            if lang == "en" and form == "doc":
                # Keep the answers so the report can say which sounds it hears and which it misses.
                for i, case in enumerate(cases):
                    audio_rows.append({"clip": os.path.basename(case["path"]), "expected": case["category"],
                                       "top5": [categories[j] for j in order[i][:5]]})

    if args.audio_only:
        report = {"model": args.model, "revision": os.path.basename(e.path), "load_s": e.load_s,
                  "audio": r_audio, "audio_rows": audio_rows, "clips": len(cases),
                  "audio_tokens": e.audio_tokens,
                  "mlx_peak_gb": round(mx.get_peak_memory() / 1e9, 2),
                  "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2)}
        path = f"{OUT}/mmembed-audio-{time.strftime('%H%M%S', time.gmtime())}.out"
        with open(path, "w") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=1)
        print(json.dumps({"event": "scored", **{k: v for k, v in report.items() if k != "audio_rows"}}), flush=True)
        print(json.dumps({"event": "wrote", "path": path}), flush=True)
        print(json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}), flush=True)
        return

    images = flickr_cases(2 if args.smoke else args.images)
    image_emb = e.image([c["image"] for c in images])
    all_captions, owner = [], []
    for i, case in enumerate(images):
        for caption in case["captions"]:
            all_captions.append(DOC_PREFIX + caption)
            owner.append(i)
    caption_emb = e.text(all_captions, batch=32)
    scores = image_emb @ caption_emb.T
    # A hit is any caption of the right picture, so score against the best caption of each picture.
    best = np.full((len(images), len(images)), -2.0)
    for j, owner_index in enumerate(owner):
        best[:, owner_index] = np.maximum(best[:, owner_index], scores[:, j])
    r_image = recall(best, np.arange(len(images)))
    print(json.dumps({"event": "image_text", "images": len(images), "captions": len(all_captions), **r_image}),
          flush=True)

    text_emb = e.text([DOC_PREFIX + p for p in PASSAGES])
    query_emb = e.text([QUERY_PREFIX + q for q, _ in QUERIES])
    r_text = rank_report(query_emb, text_emb, np.array([i for _, i in QUERIES]))
    print(json.dumps({"event": "text_text", **r_text}), flush=True)

    report = {"model": MODEL, "revision": os.path.basename(e.path), "load_s": e.load_s,
              "audio": r_audio, "image": r_image, "text": r_text,
              "audio_tokens": e.audio_tokens, "image_tokens": e.image_tokens,
              "clips": len(cases), "images_n": len(images), "audio_rows": audio_rows,
              "mlx_peak_gb": round(mx.get_peak_memory() / 1e9, 2),
              "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2)}
    stamp = time.strftime("%H%M%S", time.gmtime())
    path = f"{OUT}/mmembed-{stamp}.out"
    with open(path, "w") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print(json.dumps({"event": "scored", **{k: v for k, v in report.items() if k not in ("revision",)}},
                     ensure_ascii=False), flush=True)
    print(json.dumps({"event": "wrote", "path": path}), flush=True)
    print(json.dumps({"event": "end", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}), flush=True)


if __name__ == "__main__":
    main()
