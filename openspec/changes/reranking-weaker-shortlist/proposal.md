# Measure reranking after a weaker shortlist

## Why

The reranking reference page says a weaker shortlist was not tested: on 2026-12-12 the
`qwen3-embedding:8b` embedding left more room in the top five than the 0.6b one, and
reranking after it was not measured.

## What Changes

- `rerank_eval.py` takes `--embed` and `--instruct` and reports the embedding's own recall
  beside the reranked recall.
- A research page records the 2026-12-31 runs with `qwen3-embedding:8b` and with the
  instruction; the reference page's limits and measured section say what was found.

## Capabilities

### New Capabilities

None: an evaluation option and its measurements; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/capabilities/reranking/scripts/rerank_eval.py`
- `docs/research/capabilities/reranking/reranking-weaker-shortlists.md`
- `docs/reference/capabilities/reranking.md`
- `CHANGELOG.md`
