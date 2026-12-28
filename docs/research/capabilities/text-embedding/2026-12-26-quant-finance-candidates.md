---
subject: local-models:research:text-embedding:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-embedding.md
---

# Quant-finance candidates for text embedding (2026-12-26)

This page records the text-embedding candidates of the `text-embedding` capability that the
[2026-12-26 quant-finance survey](../../scenarios/quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Parameter counts and licences come from the Hugging Face API read on 2026-12-25 and
2026-12-26. No model was measured for this page; the [survey method](../../../governance/surveys.md) holds the tier arithmetic.

## Candidates

| Model                                           | Params | Licence      | Tier | Note                                             |
| ----------------------------------------------- | ------ | ------------ | ---- | ------------------------------------------------ |
| Qwen/Qwen3-Embedding-0.6B                       | 0.60B  | Apache-2.0   | ≤32  | about 1.3 GB BF16                                |
| Qwen/Qwen3-Embedding-4B                         | 4.02B  | Apache-2.0   | ≤32  | about 8.8 GB                                     |
| Qwen/Qwen3-Embedding-8B                         | 7.57B  | Apache-2.0   | ≤32  | about 16.7 GB; chosen (text-embedding reference) |
| BAAI/bge-m3                                     | ~0.6B  | MIT          | ≤32  | dense, sparse and multi-vector retrieval         |
| intfloat/multilingual-e5-large                  | 0.56B  | MIT          | ≤32  | multilingual                                     |
| google/embeddinggemma-2                         | 0.74B  | Apache-2.0   | ≤32  | lightweight                                      |
| Snowflake/snowflake-arctic-embed-l-v2.0         | 0.57B  | Apache-2.0   | ≤32  | multilingual                                     |
| Alibaba-NLP/gte-multilingual-base               | 0.31B  | Apache-2.0   | ≤32  | multilingual                                     |
| ibm-granite/granite-embedding-278m-multilingual | 0.28B  | Apache-2.0   | ≤32  | lightweight                                      |
| FinLang/finance-embeddings-investopedia         | 0.11B  | CC-BY-NC-4.0 | ≤32  | finance-domain embedding; non-commercial         |

## Notes

- `Qwen/Qwen3-Embedding-8B` and `Qwen/Qwen3-Embedding-0.6B` are the catalog's chosen models; their
  host measurements are on the
  [text-embedding reference page](../../../reference/capabilities/text-embedding.md).
- `FinLang/finance-embeddings-investopedia` is non-commercial.
- Multimodal embeddings are on the [multimodal-embedding candidates page](../multimodal-embedding/2026-12-26-quant-finance-candidates.md);
  code retrieval is on the [code-retrieval candidates page](../code-retrieval/2026-12-26-quant-finance-candidates.md).
