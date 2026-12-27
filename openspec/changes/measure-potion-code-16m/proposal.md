## Why

The code-retrieval reference page lists the catalog alternative `potion-code-16m` as not
measured; the 2026-12-17 measurements cover only the chosen `blink-code-16m`, on semble 0.9.1.
The runtime is now semble 0.9.2 and `potion-code-16m` is in the local Hugging Face cache, so the
two models can be compared in one run on this repository.

## What Changes

- `blink_eval.py` gains a `--model` option (default: semble's own default) that passes the model
  name to `SembleIndex.from_path(model_path=...)` and records it in the evidence file.
- A research page `docs/research/code-retrieval/2026-12-27-potion-code-16m.md` records the
  comparison of `blink-code-16m` and `potion-code-16m` on this repository with semble 0.9.2.
- The code-retrieval reference page, the two research indexes and the CHANGELOG link the page.

## Capabilities

### New Capabilities

None: a dated measurement record and one option on its script; `.openspec.yaml` sets
`skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/capabilities/code_retrieval/scripts/blink_eval.py`
- `docs/research/code-retrieval/2026-12-27-potion-code-16m.md`, new
- `docs/research/code-retrieval/README.md`
- `docs/research/README.md`
- `docs/reference/capabilities/code-retrieval.md`
- `CHANGELOG.md`
