---
subject: local-models:research:multimodal-embedding:2026-10-12-embeddinggemma-2-and-jina-omni
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/multimodal-embedding.md
---

# Multimodal retrieval shortlist: EmbeddingGemma 2 and jina-embeddings-v5-omni-small (2026-10-12)

This page records the shortlist of the multimodal-retrieval role as it stood on 2026-10-08 and
2026-10-12. Neither candidate was measured in this record. It was absorbed from
`~/projects/local-ai-evals` on 2026-12-17.

| Arm        | Model                                  | Revision                                   | Licence      | Runtime and disposition                                                                               |
| ---------- | -------------------------------------- | ------------------------------------------ | ------------ | ----------------------------------------------------------------------------------------------------- |
| Primary    | `google/embeddinggemma-2`              | `914f7f89142e33e77833254d9c9b90c3cef7303b` | Apache-2.0   | Ollama 0.40.1 MLX runner; native modalities text, image and audio; video held; awaiting native parity |
| Challenger | `jinaai/jina-embeddings-v5-omni-small` | `5c54692f22e186fc12ea38a9193e3ff9e1cda2a3` | CC-BY-NC-4.0 | A complete multimodal path was required; non-commercial qualification only                            |

The role's effect was cross-modal retrieval in a pinned unified embedding space over text,
image, audio and video. There is no measurement and no evidence directory for either
candidate. The host's chosen model, the 4-bit `mlx-community/embeddinggemma-2-4bit` under the
`mmembed` runtime (whose bf16 original was compared with it), was measured separately on
2026-12-09; see the
[reference page](../../reference/capabilities/multimodal-embedding.md).
