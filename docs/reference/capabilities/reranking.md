---
subject: local-models:reference:capability:reranking
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/reranking/jina-native-reranker-pilots.md
    - ../../research/capabilities/reranking/reranking.md
    - ../../research/capabilities/reranking/reranking-measured-again.md
---

# Reranking

Reorder a shortlist of candidates by relevance to a query. Status in the catalog: `chosen`; chosen `jina-reranker-v3-5`; alternatives none. The catalog entry is `[reranking]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`jina-reranker-v3-5` lifts retrieval among near distractors from 35% to 65% at rank one, at a
median of 23 ms per query. The gain measured is at the first place only: after the 0.6B embedding
the right answer is already in the top five for 95% of the questions, and reranking leaves that
unchanged. Whether it helps the top five after an embedding with a weaker shortlist is not
measured. Its licence is CC-BY-NC-4.0: no commercial use; for that, use Qwen3-Reranker-0.6B or
bge-reranker (Apache-2.0), neither measured here. Hindsight uses `mmarco-minilm-l12`, its own choice.

## Measured on this host

20 questions over 202 passages (20 targets and 182 near distractors), top 20 from the 0.6B
embedding. On 2026-12-23, after reranking, 13 of 20 were at rank one and 19 of 20 in the top five.
Before reranking they are 7 and 19, counted from the order kept from the earlier run and not scored
again that day; no question lost its first place. On the 20 targets alone the reranker put all 20
first. The slowest query took 1,023 ms on the first set and 53 ms on the second. The scores
equal those of 2026-12-09. Evidence: `build/evidence/reranking/`, and
`build/evidence/loose/retr_hard.json` for the order before reranking.

A 2026-10-12 native pilot of the same checkpoint passed a six-query authored corpus (mean
NDCG@5 0.9914) and stopped on SciFact at a resource ceiling after 17 of 20 queries
(`build/evidence/local-ai-evals/`).

## Run it

`local-models eval reranking recall` (ticket, hindsight-embed); `--hard` for the distractor set.

## Limits and unproved

Twenty questions in one language on one self-made corpus are few; the counts say what happened
here and no more. The order before reranking was not scored in the same run: the comparison
uses the order kept from the earlier run and assumes the new candidates match it. The
embedding got the bare question, while the [text-embedding page](text-embedding.md) advises an
instruction; reranking that shortlist was not measured. A weaker shortlist was not tested
either: on 2026-12-12 other embeddings left more room in the top five, and reranking after them
was not measured. No other reranker was measured, and neither was `mmarco-minilm-l12`, the one
Hindsight uses. The 2026-10-12 SciFact pilot stopped after 17 of 20 queries with quality not
evaluated, so no SciFact quality figure is used. The gain is at the first place only:
after the 0.6B embedding the right answer is already in the top five for 95% of the questions.

## Research

- [jina-reranker-v3.5 native pilots: authored bilingual corpus and SciFact (2026-10-12)](../../research/capabilities/reranking/jina-native-reranker-pilots.md)
- [Retrieval with near distractors, and reranking (2026-12-09)](../../research/capabilities/reranking/reranking.md)
- [Reranking measured again, with evidence kept (2026-12-23)](../../research/capabilities/reranking/reranking-measured-again.md)
