# Record mmarco-minilm-l12 on the reranking sets

## Why

The reranking reference page says `mmarco-minilm-l12`, the cross-encoder Hindsight uses, was
not measured. `rerank_eval.py` now takes `--reranker mmarco`, and both sets were run with it on
2027-01-02.

## What Changes

- New research page `docs/research/capabilities/reranking/reranking-mmarco.md` with the clean
  and `--hard` results and their tickets.
- The reranking reference page, the research index and `CHANGELOG.md` point to it.

## Capabilities

### New Capabilities

None: a recorded measurement; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/reranking/reranking-mmarco.md`
- `docs/research/capabilities/reranking/README.md`
- `docs/reference/capabilities/reranking.md`
- `CHANGELOG.md`
