---
subject: local-models:reference:capability:text-embedding
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/text-embedding/embedding-shortlist.md
    - ../../research/capabilities/text-embedding/text-embedding.md
---

# Text embedding

Map text to vectors whose distance follows meaning, for search and deduplication. Status in the catalog: `chosen`; chosen `qwen3-embedding-8b`, `qwen3-embedding-0-6b`; alternatives `multilingual-e5-small`. The catalog entry is `[text-embedding]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

Two defaults with different costs: `qwen3-embedding-8b` for quality (hit@1 0.630 on 146
long-tail questions) and `qwen3-embedding-0-6b` for latency (0.569), with the 8B 4.6 times
slower to encode. Queries carry the instruction in their text
(`Instruct: <task>\nQuery:<question>`): Ollama ignores an `instruction` field in the
request. Hindsight uses `multilingual-e5-small` (0.610 on the same questions), a choice that
holds up.

## Measured on this host

146 T2Reranking questions plus 20 near-synonym questions over 2,518 passages. Evidence:
`build/evidence/embed-hard-112435.out`; the encoding times behind "4.6 times" (766 s against
168 s) are in the 2026-12-09 research page only.

## Run it

`local-models eval text-embedding hard` (ticket).

## Limits and unproved

One run; T2Reranking is translated from an English set; e5-small was not measured on
Hindsight's own corpus and queries. Which default a quality-first consumer gets is decided
when the first one appears.

## Research

- [Text embedding shortlist and the `/v1/embeddings` contract (2026-10-12)](../../research/capabilities/text-embedding/embedding-shortlist.md)
- [Text embedding: Qwen3-Embedding and e5-small (2026-12-09)](../../research/capabilities/text-embedding/text-embedding.md)
