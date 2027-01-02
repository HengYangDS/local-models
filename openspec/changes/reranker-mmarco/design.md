## Context

`rerank_eval.py` scores the 20-question Chinese set (clean: 20 passages; `--hard`: 202 passages
and each query's top 20 from an Ollama embedding) with the jina reranker, whose snapshot ships
its own `rerank` module. `mmarco-minilm-l12` (`cross-encoder/mmarco-mMiniLMv2-L12-H384-v1`,
revision `1427fd65`) is a standard transformers cross-encoder used by Hindsight.

## Goals / Non-Goals

**Goals:** run the same two sets through mmarco; keep the default jina run unchanged.

**Non-Goals:** changing the candidate sets, the queries or the scoring.

## Decisions

- **`--reranker {jina,mmarco}` selects the model; the snapshot path comes from the catalog.**
  The jina branch keeps its module import; the mmarco branch loads the tokenizer and sequence
  classifier with transformers and ranks the candidates by the logit in batches of 16, on CPU.
- **Ties keep the original candidate order**, as the jina order does.

## Risks / Trade-offs

One run each; the two rerankers differ in architecture and training data, which is the point.
