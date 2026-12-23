---
subject: local-models:reference:capability:reranking
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/reranking/2026-10-12-jina-native-reranker-pilots.md
    - ../../research/reranking/2026-12-09-reranking.md
    - ../../research/reranking/2026-12-23-reranking-measured-again.md
---

# Reranking

Reorder a shortlist of candidates by relevance to a query. Status in the catalog: `chosen`; chosen `jina-reranker-v3-5`; alternatives none. The catalog entry is `[reranking]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`jina-reranker-v3-5` lifts retrieval among near distractors from 35% to 65% at rank one, at a
median of 23 ms per query. It does not improve the top five there: the embedding alone already
has the right answer among them for 95% of the questions, and so does the reranked order. Use it
where only the first result is read. Its licence is CC-BY-NC-4.0: no commercial use; for that,
use Qwen3-Reranker-0.6B or bge-reranker (Apache-2.0), neither measured here.
Hindsight uses `mmarco-minilm-l12`, its own choice.

## Measured on this host

20 questions over 202 passages (20 targets and 182 near distractors), top 20 from the 0.6B
embedding, on 2026-12-23: 13 of 20 at rank one after reranking against 7 before, with none lost,
and 19 of 20 in the top five both before and after. On the 20 targets alone the reranker put all
20 first. The slowest query took 1,023 ms on the first set and 53 ms on the second. The scores
equal those of 2026-12-09. Evidence: `build/evidence/reranking/`, and
`build/evidence/loose/retr_hard.json` for the order before reranking.

A 2026-10-12 native pilot of the same checkpoint passed a six-query authored corpus (mean
NDCG@5 0.9914) and stopped on SciFact at a resource ceiling after 17 of 20 queries
(`build/evidence/local-ai-evals/`).

## Run it

`local-models eval reranking recall` (ticket, hindsight-embed); `--hard` for the distractor set.

## Research

- [2026-10-12-jina-native-reranker-pilots](../../research/reranking/2026-10-12-jina-native-reranker-pilots.md)
- [2026-12-09-reranking](../../research/reranking/2026-12-09-reranking.md)
- [2026-12-23-reranking-measured-again](../../research/reranking/2026-12-23-reranking-measured-again.md)
