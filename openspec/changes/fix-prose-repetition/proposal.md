# Fix prose repetition flagged by the prose gate

## Why

The prose gate's Vale policy (`Vale.Repetition`) failed on four places where the previous
rename commit's wording replacement left a repeated word (`the the`, `repository repository`).

## What Changes

- Remove the repeated words in the two affected research pages.

## Capabilities

### New Capabilities

None: wording fix; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/instruction-extraction/proposal-contract-and-replays.md`
- `docs/research/workstation/retrospective-2026-12-16.md`
