---
subject: local-models:research:multimodal-embedding:embeddinggemma-2-zh-image
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/multimodal-embedding.md
---

# EmbeddingGemma 2, 4-bit: Chinese image captions (2027-01-02)

The 2026-12-09 page measured the picture-to-text task on English captions only and left Chinese
image retrieval for this run. On 2027-01-02 the model read 100 Flickr8k images against 500 Simplified
Chinese captions and against the English captions of the same images in one run. `qwen4:35b-a3b-q4_K_M`
in Ollama translated the English captions into Chinese first (100 batch replies, 5 lines each,
no per-caption fallback, 139.9 s; fixture `fixtures/flickr8k-captions-zh.json`).

## Results

`local-models eval multimodal-embedding cross-modal --zh-captions`, `mlx-community/embeddinggemma-2-4bit`
(revision `8ab839e`), load 1.0 s, MLX peak 2.14 GB, process peak 2.56 GB:

| Task                                           | Images | Captions | recall@1 | recall@5 | Median rank |
| ---------------------------------------------- | ------ | -------- | -------- | -------- | ----------- |
| Image to English captions, 500 images          | 500    | 2,500    | 85.2%    | 98.6%    | 1           |
| Image to English captions, the 100 images      | 100    | 500      | 95.0%    | 100%     | 1           |
| Image to Chinese captions, the same 100 images | 100    | 500      | 87.0%    | 100%     | 1           |

- **Chinese image retrieval works, 8 points below English on the same images.** 87 of 100 images
  rank a Chinese caption of theirs first and all 100 land in the top five; with the English
  captions of the same 100 images, 95 rank first and all are in the top five. The 500-image
  English row is the same 85.2% and 98.6% as on 2026-12-09.
- **The other tasks are unchanged.** The 20-passage Chinese text set is 100% first, and the audio
  results are the 2026-12-09 ones (English labels 21.8% first and 48.4% top five, Chinese 15.6%
  and 48.6%).
- **The Chinese figures include translation quality.** The captions are qwen4's translations, not
  human-written ones; a caption that mistranslates the picture costs the model a hit.

## How it was run

- Translation: ticket 4127, queued 14:44:41, admitted 14:47:47, released 14:50:07 (UTC+8),
  exit 0, in the main checkout with the repository's Python.
- Evaluation: ticket 21221, queued 15:13:23, admitted 15:14:33, released 15:15:35 (UTC+8),
  exit 0: `local-models eval multimodal-embedding cross-modal --zh-captions` in the mmembed
  environment.
- The fixture holds 100 images (`s0000000.jpg` to `s0000099.jpg`), 5 captions each; the
  evaluation scores the fixture's images among those loaded (100 of the 500) and scores the
  English captions of the same images from the scores already computed.

## Evidence

- `build/evidence/mmembed/results/mmembed-071534.out`, `build/evidence/mmembed/zh-image-20270102.ticket.log`
  and `zh-image-20270102.ticket.log.out`.
- `build/evidence/mmembed/zh-captions-065007.out`, `build/evidence/mmembed/zh-captions-20270102.ticket.log`
  and `zh-captions-20270102.ticket.log.out`; the script `build/evidence/mmembed/translate_zh_captions.py`.
- `fixtures/flickr8k-captions-zh.json` (source, model and prompt in its header).

## Unproved

- The Chinese captions are one model's translations, one per English caption. Human Chinese
  captions were not written or scored.
- 100 images and 500 captions, not the full 500 images; which 13 images miss the first place is
  not in the report, which keeps no per-image rows.
- The image and text tasks have 4-bit numbers here; bf16 ran on them on 2027-01-02
  ([bf16](embeddinggemma-2-bf16-image.md)).
- Video retrieval (the model card has this task) is still untested.
