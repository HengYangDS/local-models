## Why

The reranking page's headline numbers had no evidence file: the scores and timings of the
2026-12-09 run were not kept. The page also credits reranking with 95% in the top five. The
candidates kept from that run show 95% before any reranking.

`local-models doctor` reports two more upgrades since `catalog-follows-host` landed on the same
day: hindsight-embed 1.4.1, whose interpreter runs this evaluation, and semble 0.9.2.

## What Changes

- A research page of 2026-12-23 records both reranking sets measured again, with their evidence,
  and the embedding's own top five.
- The reranking reference page rests on that run and says what reranking does and does not
  improve. The 2026-12-09 page carries a dated note that points to the new one.
- `catalog/runtimes.toml` declares hindsight-embed 1.4.1 and semble 0.9.2.

## Capabilities

### New Capabilities

None: a record of measurements and two declared versions; `.openspec.yaml` sets
`skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/reranking/2026-12-23-reranking-measured-again.md`, `2026-12-09-reranking.md` and
  `README.md` beside it
- `docs/research/README.md`, which also lacked two text-generation pages, and a corrected sentence in
  `docs/research/multimodal-embedding/2026-12-09-embeddinggemma-2.md`
- `docs/reference/capabilities/reranking.md`
- `catalog/runtimes.toml`
- `CHANGELOG.md`
