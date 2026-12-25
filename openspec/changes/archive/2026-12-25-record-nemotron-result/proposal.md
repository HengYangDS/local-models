## Why

The 64 to 96 GB tier package `nemotron-3.5-super-vl-120b-a12b-q4-0` was measured only by the
llama.cpp smoke of 2026-12-18, four prompts at an 8,192-token context with the answers unscored.
On 2026-12-24 the scored answers ran and passed all 16 checks. The long-context evaluation was
attempted three times between 2026-12-24 and 2026-12-25 without a result: two attempts were
refused by the memory guard before load and one was stopped by the pressure watchdog about 3 s
into the first prompt. The reasoning-level evaluation has not been attempted. The reference page
still says the package has not been measured beyond the smoke.

## What Changes

- A research page records the scored answers of 2026-12-24 and the three attempts at long context,
  and says that the reasoning-level evaluation has not run.
- The text-generation reference page records the scored result, corrects what the package has
  measured, and the research indexes and changelog name the new page.

## Capabilities

### New Capabilities

None: a record of measurements; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/text-generation/2026-12-24-nemotron-scored-answers.md`, new
- `docs/research/text-generation/README.md`, `docs/research/README.md`
- `docs/reference/capabilities/text-generation.md`
- `CHANGELOG.md`
