# Record mmarco-minilm-l12 on the other three shortlists

## Why

The 2027-01-02 mmarco page recorded only the clean set and the 0.6B plain `--hard` shortlist;
the 2026-12-31 page had three more shortlists for jina (8b plain, 8b instruct, 0.6B instruct).
On 2027-01-02 the same three were run with `--reranker mmarco`, each in its own ticket.

## What Changes

- The research page `docs/research/capabilities/reranking/reranking-mmarco.md` gains the three
  shortlists, their tickets and the comparison with the jina rows.
- The reranking reference page and `CHANGELOG.md` carry the four-shortlist result.

## Capabilities

### New Capabilities

None: a recorded measurement; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/reranking/reranking-mmarco.md`
- `docs/reference/capabilities/reranking.md`
- `CHANGELOG.md`
