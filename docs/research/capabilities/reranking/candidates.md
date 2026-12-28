---
subject: local-models:research:reranking:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/reranking.md
---

# Reranking candidates

Candidates for the `reranking` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs read on 2026-12-25 and 2026-12-26; the shared method is the
[survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

## Candidates

| Model                                      | Params | Licence      | Tier | Note                                          |
| ------------------------------------------ | ------ | ------------ | ---- | --------------------------------------------- |
| Qwen/Qwen3-Reranker-0.6B                   | 0.60B  | Apache-2.0   | ≤32  |                                               |
| Qwen/Qwen3-Reranker-4B                     | 4.02B  | Apache-2.0   | ≤32  |                                               |
| Qwen/Qwen3-Reranker-8B                     | 8.19B  | Apache-2.0   | ≤32  |                                               |
| Qwen/Qwen3-VL-Reranker-2B                  | 2.13B  | Apache-2.0   | ≤32  | text and image                                |
| Qwen/Qwen3-VL-Reranker-8B                  | 8.77B  | Apache-2.0   | ≤32  | text and image                                |
| BAAI/bge-reranker-v2-m3                    | 0.57B  | Apache-2.0   | ≤32  |                                               |
| Alibaba-NLP/gte-multilingual-reranker-base | 0.31B  | Apache-2.0   | ≤32  |                                               |
| mixedbread-ai/mxbai-rerank-large-v2        | 1.54B  | Apache-2.0   | ≤32  |                                               |
| jinaai/jina-reranker-v3.5                  | 0.60B  | CC-BY-NC-4.0 | ≤32  | non-commercial; the catalog's chosen reranker |

## Notes

- For external deliverables prefer the Apache-2.0 rerankers over jina's non-commercial licence.
- `jinaai/jina-reranker-v3.5` is the catalog's chosen reranker; its host measurements are on
  the [reranking reference page](../../../reference/capabilities/reranking.md).
