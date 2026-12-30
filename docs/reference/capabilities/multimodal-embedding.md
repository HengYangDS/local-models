---
subject: local-models:reference:capability:multimodal-embedding
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/multimodal-embedding/embeddinggemma-2-and-jina-omni.md
    - ../../research/capabilities/multimodal-embedding/embeddinggemma-2.md
---

# Multimodal embedding

Map text, images and audio into one vector space. Status in the catalog: `chosen`; chosen `embeddinggemma-2-4bit`; alternatives none. The catalog entry is `[multimodal-embedding]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`embeddinggemma-2-4bit` puts text, images and audio in one space. Image to caption is solid
(85.2% first, 98.6% in the top five among 2,500 captions); audio to label is weak (21.8%
with English labels, 15.6% with Chinese). No consumer uses it.

## Measured on this host

740M parameters, 2.16 GB peak in MLX. The 4-bit conversion is not the cause of the weak
audio: the bf16 original scored within 3 points of it (Chinese recall@1 18.6% against 15.6%,
English 20.8% against 21.8%). Evidence:
`build/evidence/mmembed/`.

## Run it

`local-models eval multimodal-embedding cross-modal` (ticket, mmembed).

## Limits and unproved

Video retrieval (the model card has this task) was not tested; the image task used English
captions only, and Chinese image retrieval was not tested; the image and text tasks have 4-bit
numbers only, and bf16 was tested on audio only. The challenger `jina-embeddings-v5-omni-small`
was not measured. The original-pipeline pilot's record marks quality and consumer admission
false and leaves the whole-pipeline peak and numerical equivalence to the reference serving
stack unproved; its video input was two identical frames.

## Research

- [Multimodal retrieval shortlist: EmbeddingGemma 2 and jina-embeddings-v5-omni-small (2026-10-12)](../../research/capabilities/multimodal-embedding/embeddinggemma-2-and-jina-omni.md)
- [Multimodal embedding: EmbeddingGemma 2, 4-bit (2026-12-09)](../../research/capabilities/multimodal-embedding/embeddinggemma-2.md)
