---
subject: local-models:research:text-embedding:2026-10-12-embedding-shortlist
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/text-embedding.md
---

# Text embedding shortlist and the `/v1/embeddings` pilot (2026-10-12)

This page records the shortlist of the retrieval-embedding role and one small contract pilot of
the installed Qwen embedding model, both dated 2026-10-12. It was absorbed from
`~/projects/local-ai-evals` on 2026-12-17; its evidence is under
`build/evidence/local-ai-evals/`.

## Shortlist

- Primary: `Qwen/Qwen3-Embedding-8B`, Ollama tag `qwen3-embedding:8b`, Apache-2.0. The role
  kept the existing consumer-owned vector space until a shadow migration; it was not a new
  installation.
- Challenger: `nvidia/Nemotron-3-Embed-8B-BF16`, revision
  `d1f2f25730bbd775b99b29185134bc86653bf2d1`, under an NVIDIA licence that needed review; not
  installed and needing a Mac-native parity path.

The role's effect was labelled-query recall and NDCG in an exact versioned vector space.

## The `/v1/embeddings` pilot

Five serial `/v1/embeddings` requests encoded two bilingual queries and three owned documents
through the installed Qwen embedding model. Query instructions followed the pinned Qwen model
contract and the exact `Instruct: {instruction}\nQuery:{query}` template. The parent
independently checked the raw 4096-dimensional vectors, their L2 norm, conservation of the
reported usage against the sampled tokens, and the cosine ordering. All five requests shared
one absolute timeout. No vector database or production collection was touched.

This pilot checked the request and response contract, not retrieval quality. The host's
quality measurements of `qwen3-embedding-8b`, `qwen3-embedding-0-6b` and `multilingual-e5-small`
are on the 2026-12-09 page; see the
[reference page](../../reference/capabilities/text-embedding.md).
