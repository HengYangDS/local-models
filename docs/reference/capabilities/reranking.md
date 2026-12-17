---
subject: local-models:reference:capability:reranking
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/reranking/2026-10-12-jina-native-reranker-pilots.md
    - ../../research/reranking/2026-12-09-reranking.md
---

# Reranking

Reorder a shortlist of candidates by relevance to a query. Status in the catalog: `chosen`; chosen `jina-reranker-v3-5`; alternatives none. The catalog entry is `[reranking]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`jina-reranker-v3-5` lifts retrieval among near distractors from 35% to 65% at rank one and
95% in the top five, at a median of 21 ms per query there; on the easier 20-passage set the
median was 25 ms and the 95th percentile 509 ms. Its licence is CC-BY-NC-4.0: no commercial
use; for that, use Qwen3-Reranker-0.6B or bge-reranker (Apache-2.0), neither measured here.
Hindsight uses `mmarco-minilm-l12`, its own choice.

## Measured on this host

20 questions over 202 passages, top 20 from the 0.6B embedding. The research page describes them
as 20 targets and 180 near distractors; the evidence file holds 202.
`build/evidence/loose/retr_hard.json` holds those candidates; the run's scores and timings were
not kept on disk, so the numbers above rest on the 2026-12-09 research page alone.

A 2026-10-12 native pilot of the same checkpoint passed a six-query authored corpus (mean
NDCG@5 0.9914) and stopped on SciFact at a resource ceiling after 17 of 20 queries
(`build/evidence/local-ai-evals/`).

## Run it

`local-models eval reranking recall` (ticket, hindsight-embed); `--hard` for the distractor set.

## Research

- [2026-10-12-jina-native-reranker-pilots](../../research/reranking/2026-10-12-jina-native-reranker-pilots.md)
- [2026-12-09-reranking](../../research/reranking/2026-12-09-reranking.md)
