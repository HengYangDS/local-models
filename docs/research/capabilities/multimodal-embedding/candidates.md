---
subject: local-models:research:multimodal-embedding:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/multimodal-embedding.md
---

# Multimodal embedding candidates

Candidates for the `multimodal-embedding` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs read on 2026-12-25 and 2026-12-26; the shared method is the
[survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

## Candidates

| Model                      | Params | Licence    | Tier | Note           |
| -------------------------- | ------ | ---------- | ---- | -------------- |
| Qwen/Qwen3-VL-Embedding-2B | 2.13B  | Apache-2.0 | ≤32  | text and image |
| Qwen/Qwen3-VL-Embedding-8B | 8.14B  | Apache-2.0 | ≤32  | text and image |

## Notes

- The catalog's chosen model is `EmbeddingGemma 2 4-bit`, measured on the
  [multimodal embedding research page](2026-12-09-embeddinggemma-2.md).
- Text-only embeddings are on the [text-embedding candidates page](../text-embedding/candidates.md).
- Multimodal reranking is on the [reranking candidates page](../reranking/candidates.md).
