---
subject: local-models:research:reranking:jina-native-reranker-pilots
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/reranking.md
---

# jina-reranker-v3.5 native pilots: authored bilingual corpus and SciFact (2026-10-12)

This page records the native pilots of `jinaai/jina-reranker-v3.5-mlx`, the model the catalog
declares as `jina-reranker-v3-5`, run on 2026-10-12. The first pilot passed its own authored
corpus; the independent SciFact corpus stopped on a resource ceiling and was never finished.
Neither admitted a default. The record was absorbed from the earlier local evaluation repository on
2026-12-17; its evidence is under `build/evidence/local-ai-evals/`.

## Model and native supply

Revision `3dd4ac901ccdcac85abe3815df0a0aaaf44e4a21`, licence CC-BY-NC-4.0. Its twelve original
source, tokenizer and model files matched official sizes and Git-blob or LFS SHA-256
identities. The existing Python 3.12 uv-owned MLX-VLM environment added MLX-LM 0.32.0 and kept
all 92 prior distributions. The original loader ran with `strict=False` unchanged; all 310
backbone and two projector tensor names, shapes, dtypes and values were checked before
ranking. Original configuration keeps sixteen sliding and twelve full-attention layers; the
native truncation and blocking produced one block of 744 to 766 tokens.

## Authored bilingual corpus: passed its own rubric

Six queries and twelve documents written by the same author, against a prerendered
deterministic rubric: mean NDCG@5 0.99142111 and a top-1 maximal-relevance fraction of 1.0.
Raw model rows were saved before validation and parent scoring. The whole child took 14.64
seconds, with native query observations of about 0.19 to 0.47 seconds: single observations,
not latency or ranking. The sampled process footprint maximum was about 4.08 GiB with no
eight-GiB stopping breach.

The author supplied both the queries and the relevance labels; only the detached scoring is
deterministic, not externally validated. Sub-1024-token prompts do not exercise the
long-window masking behaviour. Sealed run:
`build/evidence/local-ai-evals/20261012T1107-jina-native-reranker-corpus/`; supply and source
review in `build/evidence/local-ai-evals/20261012T1044-jina-reranker-native-decision/`.

## SciFact: resource-stopped, then a guard refusal

The independent corpus used the first twenty test query IDs of SciFact, sorted numerically,
with the native TF-IDF top ten from all 5,183 documents and the original qrels in the ideal
NDCG@5 denominator. The independently computed baseline mean was 0.64062550 and the
preregistered absolute-gain minimum was 0.05. SciFact's CC-BY-4.0 claims and ODC-By-1.0
abstracts differ from BEIR's CC-BY-SA-4.0 redistribution card; the distinctions were kept and
nothing was republished.

- The first run completed nine queries, then the sampled physical-footprint counters reached
  9,358,854,184 bytes (about 8.72 GiB), above the agent-selected eight-GiB stopping ceiling.
  The parent terminated only its owned model group; the complete owned execution took about
  11.91 seconds. Quality was not evaluated. Evidence:
  `build/evidence/local-ai-evals/20261012T1115-independent-reranking-source/`.
- The owner then directed a 16 GiB budget for the owned process, keeping at least 24 GiB
  retained headroom (`build/evidence/local-ai-evals/20261012T1151-scifact-budget-amendment/`).
  A fresh native admission refused that request for insufficient retained headroom; no model
  process started.
- A later fresh admission allowed the 16 GiB request with no running VMs. Eight of the eleven
  remaining queries ran (IDs 51, 53, 54, 56, 57, 70, 72, 75); then available memory minus the
  full request fell below 24 GiB (estimated 38.43 GiB minus 16 GiB, about 22.43 GiB) and the
  global guard refused. The sampled process footprint maximum was about 7.09 GiB. The owned
  operation took about 14.87 seconds. Evidence:
  `build/evidence/local-ai-evals/20261012T1220-scifact-native-continuation/`.

Seventeen of the twenty outputs are sealed; IDs 94, 99 and 100 never ran. No full mean, gain
or partial-quality result is used for admission.
