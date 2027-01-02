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

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # siblings, under -I
sys.path.insert(0, os.path.abspath(os.path.join(__file__, "../../../../..")))  # src/
import argparse
import csv
import json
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

from local_models.core import fixtures, screen
from local_models.core.paths import evidence

_fixture = fixtures.load("zh-passages")
PASSAGES, QUERIES, DISTRACT = _fixture["passages"], _fixture["queries"], _fixture["distractors"]

MODEL = "mlx-community/embeddinggemma-2-4bit"
ESC = evidence("audio") + "/env/ESC-50-master"
FLICKR = evidence("mmembed") + "/flickr8k"
OUT = evidence("mmembed") + "/results"

EN_NAMES = {
    "dog": "a dog barking",
    "rain": "rain falling",
    "cat": "a cat meowing",
    "car_horn": "a car horn honking",
    "chirping_birds": "birds chirping",
    "wind": "wind blowing",
    "thunderstorm": "a thunderstorm",
    "clock_tick": "a clock ticking",
    "footsteps": "footsteps",
    "laughing": "people laughing",
    "clapping": "people clapping",
    "siren": "a siren wailing",
    "rooster": "a rooster crowing",
    "crying_baby": "a baby crying",
    "door_wood_knock": "a knock on a door",
    "helicopter": "a helicopter",
    "chainsaw": "a chainsaw",
    "church_bells": "church bells ringing",
    "drinking_sipping": "someone sipping a drink",
    "engine": "an engine running",
    "fireworks": "fireworks",
    "glass_breaking": "glass breaking",
    "hand_saw": "a hand saw",
    "insects": "insects buzzing",
    "keyboard_typing": "typing on a keyboard",
    "mouse_click": "a mouse button clicking",
    "pig": "a pig grunting",
    "pouring_water": "water pouring",
    "sea_waves": "sea waves",
    "sheep": "a sheep bleating",
    "snoring": "someone snoring",
    "toilet_flush": "a toilet flushing",
    "train": "a train",
    "vacuum_cleaner": "a vacuum cleaner",
    "washing_machine": "a washing machine",
    "water_drops": "water dripping",
    "crackling_fire": "a crackling fire",
    "crickets": "crickets chirping",
    "crow": "a crow cawing",
    "frog": "a frog croaking",
    "hen": "a hen clucking",
    "sneezing": "someone sneezing",
    "brushing_teeth": "brushing teeth",
    "can_opening": "opening a can",
    "clock_alarm": "a clock alarm",
    "door_wood_creaks": "a wooden door creaking",
    "airplane": "an airplane flying over",
    "breathing": "someone breathing",
    "coughing": "someone coughing",
    "cow": "a cow mooing",
}
ZH_NAMES = {
    "dog": "狗叫声",
    "rain": "雨声",
    "cat": "猫叫声",
    "car_horn": "汽车喇叭声",
    "chirping_birds": "鸟鸣声",
    "wind": "风声",
    "thunderstorm": "雷声",
    "clock_tick": "钟表滴答声",
    "footsteps": "脚步声",
    "laughing": "笑声",
    "clapping": "鼓掌声",
    "siren": "警报声",
    "rooster": "公鸡打鸣",
    "crying_baby": "婴儿哭声",
    "door_wood_knock": "敲门声",
    "helicopter": "直升机声",
    "chainsaw": "电锯声",
    "church_bells": "教堂钟声",
    "drinking_sipping": "喝水的声音",
    "engine": "引擎声",
    "fireworks": "烟花声",
    "glass_breaking": "玻璃破碎声",
    "hand_saw": "手锯声",
    "insects": "昆虫的嗡嗡声",
    "keyboard_typing": "敲键盘的声音",
    "mouse_click": "鼠标点击声",
    "pig": "猪叫声",
    "pouring_water": "倒水的声音",
    "sea_waves": "海浪声",
    "sheep": "羊叫声",
    "snoring": "打鼾声",
    "toilet_flush": "冲马桶的声音",
    "train": "火车声",
    "vacuum_cleaner": "吸尘器声",
    "washing_machine": "洗衣机声",
    "water_drops": "水滴声",
    "crackling_fire": "柴火燃烧声",
    "crickets": "蟋蟀叫声",
    "crow": "乌鸦叫声",
    "frog": "青蛙叫声",
    "hen": "母鸡叫声",
    "sneezing": "打喷嚏的声音",
    "brushing_teeth": "刷牙的声音",
    "can_opening": "开罐头的声音",
    "clock_alarm": "闹钟声",
    "door_wood_creaks": "木门吱呀的声音",
    "airplane": "飞机飞过的声音",
    "breathing": "呼吸声",
    "coughing": "咳嗽声",
    "cow": "牛叫声",
}

# The Chinese text set is fixtures/zh-passages.json, the same one the Qwen3-Embedding run scored, so
# the two models compare on one corpus.

QUERY_PREFIX = "task: search result | query: "
DOC_PREFIX = "title: none | text: "


def recall(scores: np.ndarray, correct: np.ndarray) -> dict:
    """scores is (queries, candidates); correct[i] is the index that answers query i."""
    order = np.argsort(-scores, axis=1)
    ranks = np.array([int(np.where(order[i] == correct[i])[0][0]) + 1 for i in range(len(correct))])
    return {
        "n": len(correct),
        "recall@1": round(float((ranks <= 1).mean()), 3),
        "recall@5": round(float((ranks <= 5).mean()), 3),
        "median_rank": int(np.median(ranks)),
    }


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
        self.image_tokens: list[int] = []

    def text(self, texts: list[str], batch: int = 16) -> np.ndarray:
        out = []
        for start in range(0, len(texts), batch):
            chunk = texts[start : start + batch]
            enc = self.tok(chunk, padding=True, return_tensors="np")
            emb = self.model(
                input_ids=mx.array(enc["input_ids"]), attention_mask=mx.array(enc["attention_mask"])
            ).text_embeds
            out.append(np.array(emb))
        return np.concatenate(out)

    def _special(self, name: str, token: str) -> int:
        """The token id: from the attribute when the tokenizer sets one, else from the string."""
        value = getattr(self.tok, name, None)
        return int(value) if isinstance(value, int) else self.tok.convert_tokens_to_ids(token)

    def _audio_ids(self, n: int) -> tuple[list[int], list[int]]:
        ids = (
            [self._special("boa_token_id", "<|audio>")]
            + [self.tok.audio_token_id] * n
            + [self._special("eoa_token_id", "<audio|>")]
        )
        return ids, [1] * len(ids)

    def audio(self, wavs: list[np.ndarray], batch: int = 8) -> np.ndarray:
        out = []
        for start in range(0, len(wavs), batch):
            chunk = wavs[start : start + batch]
            feats = self.fe(
                chunk, sampling_rate=16000, return_tensors="np", return_attention_mask=True
            )
            features = mx.array(feats["input_features"])
            feats_mask = mx.array(feats["input_features_mask"])
            if self.audio_tokens is None:
                # Ask the encoder once how many tokens one clip becomes, rather than assume it.
                n = int(self.model.get_audio_features(features[:1], feats_mask[:1]).shape[0])
                self.audio_tokens = n
            ids, mask = self._audio_ids(self.audio_tokens)
            ids = np.array(ids)[None, :].repeat(len(chunk), 0)
            mask = np.array(mask)[None, :].repeat(len(chunk), 0)
            emb = self.model(
                input_ids=mx.array(ids),
                attention_mask=mx.array(mask),
                input_features=features,
                input_features_mask=feats_mask,
            ).text_embeds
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
            if n not in self.image_tokens:
                self.image_tokens.append(n)
            ids = (
                [self._special("boi_token_id", "<|image>")]
                + [self.tok.image_token_id] * n
                + [self._special("eoi_token_id", "<image|>")]
            )
            ids = np.array(ids)[None, :]
            emb = self.model(
                input_ids=mx.array(ids),
                attention_mask=mx.array(np.ones_like(ids)),
                pixel_values=pixel,
                image_position_ids=position,
            ).text_embeds
            out.append(np.array(emb)[0])
        return np.stack(out)


def esc_cases(per_class: int) -> list[dict]:
    with open(f"{ESC}/meta/esc50.csv") as fh:
        rows = list(csv.DictReader(fh))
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
                captions = [
                    c.strip()
                    for c in tar.extractfile(name[:-4] + ".txt").read().decode("utf-8").splitlines()
                    if c.strip()
                ]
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
    docs = [p for _, p in PASSAGES] + DISTRACT
    index = {pid: i for i, (pid, _) in enumerate(PASSAGES)}
    queries = [q for _, q, _ in QUERIES]
    correct = [index[gold] for _, _, gold in QUERIES]
    return docs, queries, correct


def rank_report(emb_q: np.ndarray, emb_c: np.ndarray, correct: np.ndarray) -> dict:
    scores = emb_q @ emb_c.T  # both sides are unit length, so this is cosine similarity
    return recall(scores, correct)


def best_of(scores: np.ndarray, owner: list[int]) -> dict:
    """Recall of each query against its own item, a hit being any of the item's candidates."""
    best = np.full((len(scores), max(owner) + 1), -2.0)
    for j, item in enumerate(owner):
        best[:, item] = np.maximum(best[:, item], scores[:, j])
    return recall(best, np.arange(best.shape[1]))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true", help="two clips, two pictures, two queries")
    parser.add_argument("--per-class", type=int, default=10)
    parser.add_argument("--images", type=int, default=500)
    parser.add_argument(
        "--hard-only", action="store_true", help="score only the 202-passage Chinese set, then stop"
    )
    parser.add_argument(
        "--model", default=MODEL, help="HF repo or local path of the embedding model"
    )
    parser.add_argument("--audio-only", action="store_true", help="score the sound task only")
    parser.add_argument(
        "--zh-captions",
        action="store_true",
        help="also score the Chinese captions of the fixture's images, and their English captions",
    )
    args = parser.parse_args()
    if args.per_class < 1:
        parser.error("--per-class must be at least 1")

    os.makedirs(OUT, exist_ok=True)
    screen.event("start", smoke=args.smoke)
    e = Embedder(args.model)
    screen.event(
        "loaded", seconds=e.load_s, mlx_peak_gb=round(mx.get_peak_memory() / 1000000000.0, 2)
    )

    if args.hard_only:
        docs, queries, correct = hard_set()
        emb_c = e.text([DOC_PREFIX + d for d in docs], batch=32)
        emb_q = e.text([QUERY_PREFIX + q for q in queries], batch=32)
        r_hard = rank_report(emb_q, emb_c, np.array(correct))
        screen.event("text_hard", docs=len(docs), **r_hard)
        stamp = time.strftime("%H%M%S", time.gmtime())
        path = f"{OUT}/mmembed-hard-{stamp}.out"
        with open(path, "w") as fh:
            json.dump(
                {
                    "model": args.model,
                    "docs": len(docs),
                    **r_hard,
                    "mlx_peak_gb": round(mx.get_peak_memory() / 1e9, 2),
                },
                fh,
                ensure_ascii=False,
                indent=1,
            )
        screen.event("wrote", path=path)
        screen.event("end")
        return

    cases = esc_cases(1)[:2] if args.smoke else esc_cases(args.per_class)
    wavs = [np.asarray(load_audio(c["path"], sr=16000), dtype=np.float32) for c in cases]
    audio_emb = e.audio(wavs)
    screen.event("audio", n=len(cases), tokens=e.audio_tokens)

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
            screen.event("audio_text", lang=lang, form=form, **r_audio[key])
            if lang == "en" and form == "doc":
                # Keep the answers so the report can say which sounds it hears and which it misses.
                for i, case in enumerate(cases):
                    audio_rows.append(
                        {
                            "clip": os.path.basename(case["path"]),
                            "expected": case["category"],
                            "top5": [categories[j] for j in order[i][:5]],
                        }
                    )

    if args.audio_only:
        report = {
            "model": args.model,
            "revision": os.path.basename(e.path),
            "load_s": e.load_s,
            "audio": r_audio,
            "audio_rows": audio_rows,
            "clips": len(cases),
            "audio_tokens": e.audio_tokens,
            "mlx_peak_gb": round(mx.get_peak_memory() / 1e9, 2),
            "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2),
        }
        path = f"{OUT}/mmembed-audio-{time.strftime('%H%M%S', time.gmtime())}.out"
        with open(path, "w") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=1)
        screen.event("scored", **{k: v for k, v in report.items() if k != "audio_rows"})
        screen.event("wrote", path=path)
        screen.event("end")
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
    screen.event("image_text", images=len(images), captions=len(all_captions), **r_image)

    r_image_zh = r_image_en_same = None
    if args.zh_captions:
        fixture = fixtures.load("flickr8k-captions-zh")
        by_name = {entry["name"]: entry for entry in fixture["images"]}
        rows = [
            (i, by_name[case["name"]]) for i, case in enumerate(images) if case["name"] in by_name
        ]
        if not rows:
            parser.error(
                "--zh-captions: none of the loaded images is in the Chinese caption fixture"
            )
        idx = [i for i, _ in rows]
        zh_texts, zh_owner = [], []
        for k, (_, entry) in enumerate(rows):
            for caption in entry["captions"]:
                zh_texts.append(DOC_PREFIX + caption)
                zh_owner.append(k)
        zh_scores = image_emb[idx] @ e.text(zh_texts, batch=32).T
        r_image_zh = {
            "images": len(rows),
            "captions": len(zh_texts),
            **best_of(zh_scores, zh_owner),
        }
        # The English captions of the same images, from the scores already computed for the task.
        position = {i: k for k, i in enumerate(idx)}
        en_cols = [j for j, owner_index in enumerate(owner) if owner_index in position]
        en_scores = scores[np.ix_(idx, en_cols)]
        en_owner = [position[owner[j]] for j in en_cols]
        r_image_en_same = {
            "images": len(rows),
            "captions": len(en_cols),
            **best_of(en_scores, en_owner),
        }
        screen.event("image_text_zh", **r_image_zh)
        screen.event("image_text_en_same_images", **r_image_en_same)

    passages, queries = PASSAGES[:2], QUERIES
    if not args.smoke:
        passages = PASSAGES
    else:
        ids = {pid for pid, _ in passages}
        queries = [q for q in QUERIES if q[2] in ids][:2]
    text_emb = e.text([DOC_PREFIX + p for _, p in passages])
    index = {pid: i for i, (pid, _) in enumerate(passages)}
    query_emb = e.text([QUERY_PREFIX + q for _, q, _ in queries])
    r_text = rank_report(query_emb, text_emb, np.array([index[gold] for _, _, gold in queries]))
    screen.event("text_text", **r_text)

    report = {
        "model": args.model,
        "revision": os.path.basename(e.path),
        "load_s": e.load_s,
        "audio": r_audio,
        "image": r_image,
        "text": r_text,
        "audio_tokens": e.audio_tokens,
        "image_tokens": sorted(e.image_tokens),
        "clips": len(cases),
        "images_n": len(images),
        "audio_rows": audio_rows,
        "mlx_peak_gb": round(mx.get_peak_memory() / 1e9, 2),
        "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 2),
    }
    if r_image_zh is not None:
        report["image_zh"] = r_image_zh
        report["image_en_same_images"] = r_image_en_same
    stamp = time.strftime("%H%M%S", time.gmtime())
    path = f"{OUT}/mmembed-{stamp}.out"
    with open(path, "w") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    screen.event("scored", **{k: v for k, v in report.items() if k != "audio_rows"})
    screen.event("wrote", path=path)
    screen.event("end")


if __name__ == "__main__":
    main()
