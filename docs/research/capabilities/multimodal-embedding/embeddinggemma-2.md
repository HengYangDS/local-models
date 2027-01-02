---
subject: local-models:research:multimodal-embedding:embeddinggemma-2
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/multimodal-embedding.md
---

# Multimodal embedding: EmbeddingGemma 2, 4-bit (2026-12-09)

This page holds the multimodal-embedding measurement of the 2026-12-09 measurement record. It is translated from section 6 of that record, the EmbeddingGemma 2 subsection. The Chinese original is in git history at docs/records/2026-12-09-测量记录.md.

Every retrieval number before this subsection in the record came from text-only models (see [text embedding](../text-embedding/text-embedding.md)). This one switches to a model that puts text, images and sound into one vector space: EmbeddingGemma 2, 740M (270M text + 170M vision + 300M audio), with 768-dimensional output. This host uses the 4-bit conversion by mlx-community (revision `8ab839e`): loading takes 1.0 s, the MLX peak is 2.16 GB and the process peak 2.47 GB.

Following the model card's convention, task prefixes go on text only (queries use `task: search result | query: …`, entries use `title: none | text: …`); images and audio get no prefix. All three tasks use corpora already on this host that come with reference answers.

| Task                                         | Size                                | recall@1  | recall@5 | Median rank |
| -------------------------------------------- | ----------------------------------- | --------- | -------- | ----------- |
| Image → text                                 | 500 images, 2500 caption candidates | **85.2%** | 98.6%    | 1           |
| Text → text (20 easy passages)               | 20 questions                        | 100%      | 100%     | 1           |
| Text → text (202 passages, near distractors) | 20 questions                        | **35.0%** | 75.0%    | 2           |
| Audio → text (English candidates)            | 500 clips, 50 classes               | 21.8%     | 48.4%    | 6           |
| Audio → text (Chinese candidates)            | 500 clips, 50 classes               | 15.6%     | 48.6%    | 6           |

For the two audio rows the candidate texts were also tested without prefixes: English 20.8% (top five 45.2%), Chinese 18.0% (top five 46.8%), less than 2 percentage points from the prefixed version, which shows that the wording is not the bottleneck.

Four conclusions:

- **Image retrieval is the most solid part of this capability.** On 500 Flickr8k images, with all 2500 captions as candidates, 85.2% rank first and 98.6% land in the top five. Chance under this protocol is 0.04%; in other words, it is fully usable for finding descriptions from an image.
- **Audio retrieval is clearly weak, and its errors follow a pattern.** Across 50 classes, 21.8% rank first and 48.4% land in the top five, about ten times chance (2%). What it hears correctly are human sounds and machine sounds: laughing 10/10, engine 9/10, crying baby 9/10, birdsong 9/10, keyboard 8/10. What it cannot hear are ten classes with zero hits: airplane, brushing teeth, can opening, chainsaw, coughing, crackling firewood, crickets, creaking wooden door, drinking, fireworks. The errors all fall within the same family: vacuum cleaner taken for engine 8 times, sea waves and thunder each taken for wind 7 times, coughing taken for laughing 6 times, pouring water taken for a rooster 6 times, siren taken for a car horn 6 times. **It can tell "which kind of sound" but not "which one within the same family"**; for sound retrieval, take the top five and then judge by hand or in a second pass, rather than taking the first result directly.
- **Going multimodal did not cost Chinese text.** On the 202-passage near-distractor set (see [retrieval with near distractors](../reranking/reranking.md)) it ties Qwen3-Embedding-0.6B: recall@1 is 35.0% for both, top five 75.0%. (Corrected on 2026-12-23: they tie at the first place only. The 75.0% is EmbeddingGemma 2's; Qwen3-Embedding-0.6B has 95%, as [counted later](../reranking/reranking-measured-again.md).) On the 20-passage set both score full marks and cannot be told apart. So there is no reason to switch Chinese text-only retrieval to it, but also no reason to avoid it because it is multimodal: one model can handle both text and images.
- **Chinese candidate words are not much worse than English ones.** The top-five hit rate is 48.6% against 48.4%; the share ranked first is 6 percentage points lower in Chinese (15.6% against 21.8%), so the Chinese side is usable, only less stable overall than English. This agrees in direction with the earlier Qwen2-Audio conclusion on Chinese environmental sounds (51.9% against 53.7%; see [audio understanding](../audio-understanding/qwen2-audio.md)) but by a smaller margin.

Relation to the model card: the card gives 69.5 MRR@10 for MSEB audio retrieval. The protocol on this host is harder (50 short class names, live recordings from ESC-50, no reranking of any kind), so the two cannot be compared directly; only this host's measurements are recorded here.

**This is not the fault of 4-bit quantization.** The same 500 audio clips were run again with the original bf16 weights (`google/embeddinggemma-2`, revision `f9972ac`, 1.49 GB): English recall@1 20.8% (top five 52.2%, median rank 5), Chinese 18.6% (top five 49.8%); 4-bit gave 21.8% / 15.6% (top five 48.4% / 48.6%). The two differ by less than 3 percentage points, and bf16 is in fact slightly higher on top-five hits. In other words, the 4-bit conversion has no measurable loss on audio, and around 20% is this model's real level under this protocol. The image and text tasks were not run in bf16 on 2026-12-09; they were run on 2027-01-02 ([bf16](embeddinggemma-2-bf16-image.md)).

One run takes 51 seconds (500 audio clips + 500 images + 2500 captions + 40 texts). Script `src/local_models/capabilities/multimodal_embedding/scripts/mmembed_eval.py`, separate environment `mmembed/.venv` (mlx-vlm 0.8.4), results in `mmembed/results/`.

**Unproved**: video retrieval (the model card has this task) was not tested; the image task used English captions only, and Chinese image retrieval was measured later, on 2027-01-02 ([Chinese image captions](embeddinggemma-2-zh-image.md)); the image and text tasks have 4-bit numbers here; bf16 ran on them on 2027-01-02 ([bf16](embeddinggemma-2-bf16-image.md)).
