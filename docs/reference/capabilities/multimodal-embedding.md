---
subject: local-models:reference:capability:multimodal-embedding
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/multimodal-embedding/embeddinggemma-2-and-jina-omni.md
    - ../../research/capabilities/multimodal-embedding/embeddinggemma-2.md
    - ../../research/capabilities/multimodal-embedding/embeddinggemma-2-zh-image.md
    - ../../research/capabilities/multimodal-embedding/embeddinggemma-2-bf16-image.md
---

# Multimodal embedding

Map text, images and audio into one vector space. Status in the catalog: `chosen`; chosen `embeddinggemma-2-4bit`; alternatives none. The catalog entry is `[multimodal-embedding]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`embeddinggemma-2-4bit` puts text, images and audio in one space. Image to caption is solid
(85.2% first, 98.6% in the top five among 2,500 English captions; on 100 images with 500
translated Chinese captions 87.0% first and 100% top five, against 95.0% first and 100% top five
for the English captions of the same images); audio to label is weak (21.8% with English labels, 15.6% with
Chinese). No consumer uses it.

## Measured on this host

740M parameters, 2.16 GB peak in MLX. The 4-bit conversion is not the cause of the weak
audio: the bf16 original scored within 3 points of it (Chinese recall@1 18.6% against 15.6%,
English 20.8% against 21.8%). The Chinese caption task ran on 2027-01-02 (ticket 21221, 2.14 GB
MLX peak): Chinese 87.0% first and 100% top five, English on the same 100 images 95.0% and
100%; the 500-image English row stayed 85.2% and 98.6%, and the other tasks were unchanged. The bf16
original ran on all tasks on 2027-01-02 (ticket 45071, 2.53 GB MLX peak): 83.6% first and 98.2%
top five on the 500-image row, 80.0% and 100% on the 100-image Chinese row, 95.0% and 100% on
the 100-image English row, 100% on the text row; its audio rows equal the 2026-12-09 bf16 run.
Evidence: `build/evidence/mmembed/`.

## Run it

`local-models eval multimodal-embedding cross-modal` (ticket, mmembed); `--zh-captions` adds
the Chinese captions of the 100-image fixture.

## Limits and unproved

Video retrieval (the model card has this task) was not tested. Chinese image retrieval was
measured on 100 images against 500 captions translated by `qwen4:35b-a3b-q4_K_M`, not human
captions, and the report keeps no per-image rows; the image and text tasks have 4-bit and bf16
numbers (2027-01-02) from separate tickets, the bf16 rows run once each; the two precisions were
not run back to back in one ticket. The challenger `jina-embeddings-v5-omni-small`
was not measured. The original-pipeline pilot's record marks quality and consumer admission
false and leaves the whole-pipeline peak and numerical equivalence to the reference serving
stack unproved; its video input was two identical frames.

## Research

- [Multimodal retrieval shortlist: EmbeddingGemma 2 and jina-embeddings-v5-omni-small (2026-10-12)](../../research/capabilities/multimodal-embedding/embeddinggemma-2-and-jina-omni.md)
- [Multimodal embedding: EmbeddingGemma 2, 4-bit (2026-12-09)](../../research/capabilities/multimodal-embedding/embeddinggemma-2.md)
- [EmbeddingGemma 2, 4-bit: Chinese image captions (2027-01-02)](../../research/capabilities/multimodal-embedding/embeddinggemma-2-zh-image.md)
- [EmbeddingGemma 2, bf16: image and text tasks (2027-01-02)](../../research/capabilities/multimodal-embedding/embeddinggemma-2-bf16-image.md)
