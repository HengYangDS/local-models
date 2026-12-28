---
subject: local-models:research:multimodal-embedding:embeddinggemma-2-and-jina-omni
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/multimodal-embedding.md
---

# Multimodal retrieval shortlist: EmbeddingGemma 2 and jina-embeddings-v5-omni-small (2026-10-12)

This page records the shortlist of the multimodal-retrieval role as it stood on 2026-10-08 and
2026-10-12, and one native pipeline pilot of the primary arm. It was absorbed from
the earlier local evaluation repository on 2026-12-17; its evidence is under
`build/evidence/local-ai-evals/`.

| Arm        | Model                                  | Revision                                   | Licence      | Runtime and disposition                                                                               |
| ---------- | -------------------------------------- | ------------------------------------------ | ------------ | ----------------------------------------------------------------------------------------------------- |
| Primary    | `google/embeddinggemma-2`              | `914f7f89142e33e77833254d9c9b90c3cef7303b` | Apache-2.0   | Ollama 0.40.1 MLX runner; native modalities text, image and audio; video held; awaiting native parity |
| Challenger | `jinaai/jina-embeddings-v5-omni-small` | `5c54692f22e186fc12ea38a9193e3ff9e1cda2a3` | CC-BY-NC-4.0 | A complete multimodal path was required; non-commercial qualification only                            |

The role's effect was cross-modal retrieval in a pinned unified embedding space over text,
image, audio and video.

## EmbeddingGemma 2 original pipeline (2026-10-12)

The original `google/embeddinggemma-2` weights (revision `914f7f89…`, Apache-2.0) ran once
through the original Transformers pipeline on MPS: the original processor produced text,
image, audio and video inputs, four original-weight BF16 forwards completed and each returned
a finite 768-dimensional vector, all 1,376 BF16 state values matched the source, and an
independent recomputation of the pooling from retained CPU arrays matched the saved vectors
(max difference 0; not an inference replay). Evidence:
`build/evidence/local-ai-evals/20261012T1600-embeddinggemma2-original-pipeline/`.

The record marks quality and consumer admission false and the whole-pipeline peak unproved,
and numerical equivalence to the reference serving stack is unproved. The video input was two
identical ordered decoded frames, a finite native protocol only, not real video or temporal
quality; the shortlist's "video held" is the disposition on the Ollama runner.

The challenger `jinaai/jina-embeddings-v5-omni-small` was not measured and has no evidence
directory. The host's chosen model, the 4-bit `mlx-community/embeddinggemma-2-4bit` under the
`mmembed` runtime (whose bf16 original was compared with it), was measured separately on
2026-12-09; see the
[reference page](../../../reference/capabilities/multimodal-embedding.md).
