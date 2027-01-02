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
    - ../../research/capabilities/reranking/reranking-weaker-shortlists.md
    - ../../research/capabilities/reranking/reranking-mmarco.md
---

# Reranking

Reorder a shortlist of candidates by relevance to a query. Status in the catalog: `chosen`; chosen `jina-reranker-v3-5`; alternatives none. The catalog entry is `[reranking]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`jina-reranker-v3-5` lifts retrieval among near distractors from 35% to 65% at rank one, at a
median of 23 ms per query. After the 0.6B embedding the right answer is already in the top five
for 95% of the questions, and reranking leaves that unchanged. After the weaker shortlists of
`qwen3-embedding:8b` it also put 19 or 20 of 20 in the top five (16 and 18 before) and 12 of 20
first, against 13 after the 0.6B plain shortlist. Its licence is CC-BY-NC-4.0: no commercial
use; for that, use Qwen3-Reranker-0.6B or bge-reranker (Apache-2.0), neither measured here.
Hindsight uses `mmarco-minilm-l12`, its own choice. On 2027-01-02 it was measured on the same
sets: 19 of 20 clean targets first (jina 20) and, after each of the four shortlists of the 202
passages, 11 of 20 first and 19 of 20 in the top five (0.6B plain, 0.6B instruct, 8b plain,
8b instruct: jina 13, 12, 12 and 12 first, and 19, 19, 19 and 20 in the top five); the median
was 49 ms on the clean set and 56 to 66 ms on the hard sets.

## Measured on this host

20 questions over 202 passages (20 targets and 182 near distractors). On 2026-12-23, over the top
20 from the 0.6B embedding, after reranking, 13 of 20 were at rank one and 19 of 20 in the top five.
Before reranking they are 7 and 19, counted from the order kept from the earlier run and not scored
again that day; no question lost its first place. On the 20 targets alone the reranker put all 20
first. The slowest query took 1,023 ms on the first set and 53 ms on the second. The scores
equal those of 2026-12-09. On 2026-12-31, each in its own ticket, the reranker saw the top-20
shortlist of `qwen3-embedding:8b` (plain: 8 first, 16 top five; instruction: 7 and 18) and of
the 0.6B with the instruction (8 and 19); after reranking they were 12 first and 19, 12 and 20,
and 12 and 19. On 2027-01-02 `mmarco-minilm-l12`, each set in its own ticket (13037 clean,
13655 `--hard`), put 19 of 20 clean targets first (p50 49 ms, p95 182 ms) and, after the 0.6B
plain shortlist of the 202 passages (7 first and 19 top five before reranking), 11 of 20 first
and 19 of 20 in the top five (p50 56 ms, p95 71 ms). The same day mmarco ran the three other
shortlists, each in its own ticket: 8b plain (53808) 8 first and 16 top five before, 11 and
19 after (p50 58 ms, p95 191 ms); 8b instruct (54111) 7 and 18 before, 11 and 19 after (66,
79 ms); 0.6B instruct (54486) 8 and 19 before, 11 and 19 after (61, 75 ms). Evidence:
`build/evidence/reranking/`, and `build/evidence/loose/retr_hard.json` for the order before
reranking.

A 2026-10-12 native pilot of the same checkpoint passed a six-query authored corpus (mean
NDCG@5 0.9914) and stopped on SciFact at a resource ceiling after 17 of 20 queries
(`build/evidence/local-ai-evals/`).

## Run it

`local-models eval reranking recall` (ticket, hindsight-embed); `--hard` for the distractor set,
`--embed <model>` for another Ollama embedding, `--instruct` to write the task instruction into
the query, and `--reranker mmarco` to score the same candidates with the cross-encoder Hindsight
uses.

## Limits and unproved

Twenty questions in one language on one self-made corpus are few; the counts say what happened
here and no more. The 2026-12-23 comparison before reranking used the order kept from the
earlier run; the 2026-12-31 runs count the embedding's own first place and top five in the same
run. `multilingual-e5-small` was not reranked: Ollama does not serve it on this host. No reranker
other than `jina-reranker-v3-5` and `mmarco-minilm-l12`, the one Hindsight uses, was measured;
each mmarco row is one run. The
2026-10-12 SciFact pilot stopped after 17 of 20 queries with quality not evaluated, so no
SciFact quality figure is used. After the 0.6B shortlist the gain is at the first place only:
the right answer is already in the top five for 95% of the questions.

## Research

- [jina-reranker-v3.5 native pilots: authored bilingual corpus and SciFact (2026-10-12)](../../research/capabilities/reranking/jina-native-reranker-pilots.md)
- [Retrieval with near distractors, and reranking (2026-12-09)](../../research/capabilities/reranking/reranking.md)
- [Reranking measured again, with evidence kept (2026-12-23)](../../research/capabilities/reranking/reranking-measured-again.md)
- [Reranking after weaker shortlists (2026-12-31)](../../research/capabilities/reranking/reranking-weaker-shortlists.md)
- [Reranking with mmarco-minilm-l12 (2027-01-02)](../../research/capabilities/reranking/reranking-mmarco.md)
