---
subject: local-models:research:text-embedding:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-embedding.md
---

# Text embedding candidates

Candidates for the `text-embedding` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs read on 2026-12-25 and 2026-12-26; the shared method is the
[survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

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
- Multimodal embeddings are on the [multimodal-embedding candidates page](../multimodal-embedding/candidates.md);
  code retrieval is on the [code-retrieval candidates page](../code-retrieval/candidates.md).
