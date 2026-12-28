---
subject: local-models:research:reranking:2026-12-09-reranking
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/reranking.md
---

# Retrieval with near distractors, and reranking (2026-12-09)

This page joins two parts of the 2026-12-09 measurement record: retrieval with near distractors (202 passages, 20 questions), from section 6, and reranking, from section 7. The Chinese original is in git history at docs/records/2026-12-09-测量记录.md.

**Measured again on 2026-12-23** (note added on 12-23). Both reranking sets gave the same scores, and the evidence is kept this time: [the new page](2026-12-23-reranking-measured-again.md). Two statements below need correcting. The 0.6B embedding alone already has 95% in the top five here, so that figure is not a gain from reranking. And the distractors number 182, not 180.

## Retrieval with near distractors (20 questions over 202 passages)

The 20 target passages plus 180 near distractors on the same topics (sharing vocabulary, differing in key facts); each question looks only at the top 20 candidates.

| Approach                         | recall@1        | recall@5        | Latency                     |
| -------------------------------- | --------------- | --------------- | --------------------------- |
| Embedding only (0.6B)            | 35% (7/20)      | —               | encoding 202 passages 2.8 s |
| Embedding top-20, then reranking | **65% (13/20)** | **95% (19/20)** | reranking p50 21 ms         |

The distractors push embedding down to 35%, and reranking nearly doubles it. recall@5 reaches 95%, which shows that the top five after reranking almost always cover the right answer; for the use "feed the top five to a generation model" that is enough.

## Reranking

The same 20-passage corpus and the same 20 queries as the [text-embedding run](../text-embedding/2026-12-09-text-embedding.md), with `jina-reranker-v3.5-mlx` reranking all 20 passages.

| Metric   | Result                                 |
| -------- | -------------------------------------- |
| recall@1 | 20/20 = 100% (embedding at best 19/20) |
| Latency  | p50 25 ms, p95 509 ms                  |
| Load     | 0.3 s                                  |
| License  | **cc-by-nc-4.0, no commercial use**    |

Reranking recovers the two that embedding missed, at a cost of 25 milliseconds per query. The license is a problem: personal and research use is allowed; commercial use needs a switch to Qwen3-Reranker-0.6B (Apache-2.0) or bge-reranker.
