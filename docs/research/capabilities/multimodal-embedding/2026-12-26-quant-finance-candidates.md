---
subject: local-models:research:multimodal-embedding:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/multimodal-embedding.md
---

# Quant-finance candidates for multimodal embedding (2026-12-26)

This page records the multimodal-embedding candidates of the `multimodal-embedding` capability
that the
[2026-12-26 quant-finance survey](../../scenarios/quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Parameter counts and licences come from the Hugging Face API read on 2026-12-25 and
2026-12-26. No model was measured for this page; the [survey method](../../../governance/surveys.md) holds the tier arithmetic.

## Candidates

| Model                      | Params | Licence    | Tier | Note           |
| -------------------------- | ------ | ---------- | ---- | -------------- |
| Qwen/Qwen3-VL-Embedding-2B | 2.13B  | Apache-2.0 | ≤32  | text and image |
| Qwen/Qwen3-VL-Embedding-8B | 8.14B  | Apache-2.0 | ≤32  | text and image |

## Notes

- The catalog's chosen model is `EmbeddingGemma 2 4-bit`, measured on the
  [multimodal embedding research page](2026-12-09-embeddinggemma-2.md).
- Text-only embeddings are on the [text-embedding candidates page](../text-embedding/2026-12-26-quant-finance-candidates.md).
- Multimodal reranking is on the [reranking candidates page](../reranking/2026-12-26-quant-finance-candidates.md).
