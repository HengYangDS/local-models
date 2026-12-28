---
subject: local-models:research:text-embedding:2026-10-12-embedding-shortlist
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-embedding.md
---

# Text embedding shortlist and the `/v1/embeddings` contract (2026-10-12)

This page records the shortlist of the retrieval-embedding role as it stood on 2026-10-12 and
the `/v1/embeddings` contract fixture of the evaluator that lived in `~/projects/local-ai-evals`.
The page was absorbed from that repository on 2026-12-17; its evidence is under
`build/evidence/local-ai-evals/`. The evaluator package itself was not absorbed. On 2026-12-17 the
repository was archived under `~/projects/handoffs/2026-12-17-local-ai-evals/` (a Git bundle
and an evidence archive) and removed from `~/projects/`.

## Shortlist

- Primary: `Qwen/Qwen3-Embedding-8B`, Ollama tag `qwen3-embedding:8b`, Apache-2.0. The role
  kept the existing consumer-owned vector space until a shadow migration; it was not a new
  installation.
- Challenger: `nvidia/Nemotron-3-Embed-8B-BF16`, revision
  `d1f2f25730bbd775b99b29185134bc86653bf2d1`, under an NVIDIA licence that needed review; not
  installed and needing a Mac-native parity path.

The role's effect was labelled-query recall and NDCG in an exact versioned vector space.

## The `/v1/embeddings` contract fixture

The evaluator in the archived repository implemented a contract fixture for five serial
`/v1/embeddings` requests over two bilingual queries and three owned documents. Query
instructions follow the pinned Qwen model contract and the exact
`Instruct: {instruction}\nQuery:{query}` template. The client checks the raw 4096-dimensional
vectors, their L2 norm, conservation of the reported usage against the sampled tokens, and the
cosine ordering; all five requests share one absolute timeout. The fixture was
`local_ai_evals/retrieval.py` in that repository, exercised by its tests against a mock server;
the package was not absorbed here. No directory under `build/evidence/local-ai-evals/` records
a run, so this is a contract control, not a measurement of the installed model, and no number
rests on it.

This contract checked the request and response shape, not retrieval quality. The host's
quality measurements of `qwen3-embedding-8b`, `qwen3-embedding-0-6b` and `multilingual-e5-small`
are on the 2026-12-09 page; see the
[reference page](../../../reference/capabilities/text-embedding.md).
