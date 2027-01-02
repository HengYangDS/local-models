---
subject: local-models:research:multimodal-embedding:embeddinggemma-2-bf16-image
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/multimodal-embedding.md
---

# EmbeddingGemma 2, bf16: image and text tasks (2027-01-02)

The 2026-12-09 page ran the original bf16 weights on the audio task only and left the image and
text tasks at 4-bit. On 2027-01-02 the bf16 original (`google/embeddinggemma-2`, revision
`f9972ac`) ran all three tasks in one pass with `--zh-captions`: 500 images against 2,500 English
captions, the first 100 of them against 500 Chinese captions and against their English captions,
the 20-passage Chinese text set, and the 500 audio clips.

## Results

`local-models eval multimodal-embedding cross-modal --model google/embeddinggemma-2 --zh-captions`
(ticket 45071), load 1.2 s, MLX peak 2.53 GB, process peak 2.86 GB. The 4-bit column is the
2027-01-02 4-bit run (`mmembed-071534.out`, 2.14 GB MLX peak).

| Task                                      | 4-bit: recall@1 / @5 / median | bf16: recall@1 / @5 / median |
| ----------------------------------------- | ----------------------------- | ---------------------------- |
| Image to English captions, 500 images     | 85.2% / 98.6% / 1             | 83.6% / 98.2% / 1            |
| Image to English captions, the 100 images | 95.0% / 100% / 1              | 95.0% / 100% / 1             |
| Image to Chinese captions, the same 100   | 87.0% / 100% / 1              | 80.0% / 100% / 1             |
| Text to text, 20-passage set              | 100% / 100% / 1               | 100% / 100% / 1              |
| Audio, English labels                     | 21.8% / 48.4% / 6             | 20.8% / 52.2% / 5            |
| Audio, Chinese labels                     | 15.6% / 48.6% / 6             | 18.6% / 49.8% / 6            |

- **bf16 is not ahead on the image tasks in this run.** On the 500-image English row it gives
  83.6% against 85.2% (8 images fewer), on the 100-image Chinese row 80.0% against 87.0% (7
  images fewer), and the same 95.0% on the 100-image English row; the text row is full in both.
- **The bf16 audio rows equal the 2026-12-09 bf16 run** (English 20.8% and 52.2%, Chinese 18.6%
  and 49.8%), a second run of that task.
- **The bf16 rows are one run each; the 4-bit rows repeat an earlier run.** The bf16 image and
  text rows were not repeated; the 4-bit image and text rows repeat the 2026-12-09 numbers
  (85.2% and 98.6%, 100%). Whether the differences are noise is not established. On 100 images
  one image is one point.

## How it was run

- Ticket 45071: queued 15:51:53, admitted 15:52:18, released 15:54:17 (UTC+8), exit 0, in the
  main checkout.
- The bf16 snapshot is `google/embeddinggemma-2`, revision `f9972ac` (the cache's main revision,
  the weights file 1.49 GB), the one the 2026-12-09 bf16 audio run used. The other cached
  snapshot `914f7f89` holds the same files: every file under it equals the one under `f9972ac`
  except `README.md` and `.gitattributes`, which only `914f7f89` has; `model.safetensors`
  is the same `197a3296…` in both. It is the same weights, so it was not run.
- The 4-bit column is ticket 21221, `cross-modal --zh-captions`, result `mmembed-071534.out`.

## Evidence

- `build/evidence/mmembed/results/mmembed-075416.out`, `build/evidence/mmembed/bf16-image-20270102.ticket.log`
  and `bf16-image-20270102.ticket.log.out`.
- 4-bit: `build/evidence/mmembed/results/mmembed-071534.out`.
- 2026-12-09 bf16 audio: `build/evidence/mmembed/results/mmembed-audio-193829.out`.

## Unproved

- One bf16 run for the image and text rows, with no repeat or variance estimate.
- Video retrieval (the model card has this task) is untested, and the Chinese captions are one
  model's translations, not human captions.
- The 4-bit column (ticket 21221) and the bf16 column (ticket 45071) come from two separate
  tickets, not run back to back in one ticket.
