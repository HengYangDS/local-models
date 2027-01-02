# Note that the second bf16 snapshot holds the same files

## Why

The EmbeddingGemma 2 bf16 page lists the other cached snapshot `914f7f89` as not run. A
file-by-file sha256 comparison shows both cached snapshots hold identical files apart from
`README.md` and `.gitattributes`, so the other snapshot is the same weights and needs no run.

## What Changes

- The bf16 research page states the comparison and removes the unrun snapshot from its
  Unproved list; `CHANGELOG.md` records the note.

## Capabilities

### New Capabilities

None: a record correction; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/multimodal-embedding/embeddinggemma-2-bf16-image.md`
- `CHANGELOG.md`
