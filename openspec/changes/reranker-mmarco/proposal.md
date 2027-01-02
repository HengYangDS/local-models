# Measure mmarco-minilm-l12 through the reranking evaluation

## Why

The reranking reference page says no reranker other than the chosen `jina-reranker-v3-5` was
measured, and not `mmarco-minilm-l12`, the one Hindsight uses. Its weights are in the Hugging
Face cache and the hindsight-embed interpreter has torch and transformers, but `rerank_eval.py`
loads only the jina model.

## What Changes

- `rerank_eval.py` takes `--reranker {jina,mmarco}`, default `jina` as before; both snapshots
  come from the catalog. mmarco is a transformers cross-encoder scored on CPU.
- Tests cover the default, an unknown name refused, the score order and a missing snapshot
  refused.

## Capabilities

### New Capabilities

None: an evaluation option; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/capabilities/reranking/scripts/rerank_eval.py`
- `tests/capabilities/reranking/test_rerank_eval.py`
- `CHANGELOG.md`
