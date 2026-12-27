## Why

The 2026-12-26 Dory 2.0-4B smoke on the llama.cpp dory2 build stopped the math and code prompts
at the 700-token cap; the 2026-12-27 retrospective lists "whether Dory 2.0-4B would answer the
math prompt with more than 700 tokens" as unproved. A second run at a 2,048-token cap on
2026-12-27 (host ticket 97916) answered the question for the code prompt and recorded how far
the math reasoning got.

## What Changes

- A research page `docs/research/text-generation/2026-12-27-dory2-4b-cap-2048.md` records the
  2,048-token-cap rerun: the same three prompts, the same build and model, the result per case.
- The text-generation reference page, the two research indexes and the CHANGELOG link the page.

## Capabilities

### New Capabilities

None: a dated measurement record; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/text-generation/2026-12-27-dory2-4b-cap-2048.md`, new
- `docs/research/text-generation/README.md`
- `docs/research/README.md`
- `docs/reference/capabilities/text-generation.md`
- `CHANGELOG.md`
