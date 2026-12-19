## Why

The three evaluations added on 2026-12-18 (`llama-long-context`, `llama-reasoning`,
`answer-score`) have now run on `qwen4-35b-a3b-q8` and the chosen Ollama package, after the fixes
landed in the Changes `stop-group-and-rubric`, `rubric-quoted-code` and `reasoning-off-level`.
Their numbers live only in `build/evidence/text-generation/`, which is not committed; a research
page must record them and point to the files, and the reference page must name what they show.

## What Changes

- A research page records the scored comparison, the long-context run with its memory readings,
  the four reasoning levels, the runs that did not count and why, and what was not measured.
- The text-generation reference page names the three findings with their evidence and states
  that the deeper measurements cover only the Qwen4 tier package.

## Capabilities

### New Capabilities

None: a record of measurements; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/text-generation/2026-12-19-tier-packages-deeper-measurements.md`
- `docs/research/text-generation/README.md`
- `docs/reference/capabilities/text-generation.md`
