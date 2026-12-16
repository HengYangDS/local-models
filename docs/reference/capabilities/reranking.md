---
subject: local-models:reference:capability:reranking
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/reranking/2026-12-09-reranking.md
---

# Reranking

Reorder a shortlist of candidates by relevance to a query. Status in the catalog: `chosen`; chosen `jina-reranker-v3-5`; alternatives none. The catalog entry is `[reranking]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`jina-reranker-v3-5` lifts retrieval among near distractors from 35% to 65% at rank one and
95% in the top five, at 21 to 25 ms per query. Its licence is CC-BY-NC-4.0: no commercial
use; for that, use Qwen3-Reranker-0.6B or bge-reranker (Apache-2.0), neither measured here.
Hindsight uses `mmarco-minilm-l12`, its own choice.

## Measured on this host

20 questions over 202 passages (20 targets, 182 distractors), top 20 from the 0.6B embedding.
Evidence: `build/evidence/loose/retr_hard.json`.

## Run it

`local-models eval reranking recall` (ticket, hindsight-embed); `--hard` for the distractor set.

## Research

- [2026-12-09-reranking](../../research/reranking/2026-12-09-reranking.md)
