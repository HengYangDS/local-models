## Why

The 64 to 96 GB tier package `nemotron-3.5-super-vl-120b-a12b-q4-0` had no result on its
reasoning-level evaluation or its long-context evaluation: the scored smoke answers of
2026-12-24 passed, the long-context attempts were refused or stopped before any prompt result,
and reasoning had not been tried. Both ran in the night of 2026-12-25 to 2026-12-26: the math
question passed at all three levels of the thinking switch, and one of six long-context needle
cases was answered before the server was stopped on memory pressure. The reference page still
says both evaluations have no result.

## What Changes

- A research page records the three-level reasoning run and the two long-context tickets of
  2026-12-26, with their timings, resident memory and limits.
- The text-generation reference page records the new results, corrects what the package has
  measured, and the research indexes and changelog name the new page.

## Capabilities

### New Capabilities

None: a record of measurements; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/text-generation/2026-12-26-nemotron-reasoning-and-long-context.md`, new
- `docs/research/text-generation/README.md`, `docs/research/README.md`
- `docs/reference/capabilities/text-generation.md`
- `CHANGELOG.md`
