# Proposal

## Why

On 2026-12-18 the owner asked whether the local-model survey was comprehensive and widened its
memory envelope from 32 GB to 96 GB of VRAM: what runs smoothly on this host, and what a single
RTX 6000 Pro card can run when scenario experience moves to that deployment. The survey of
2026-12-09 to 2026-12-12 was driven by this host's consumers and measured one model per
capability, all within about 32 GB of peak memory. Models that need more memory, whole scenarios
outside the catalog, and the CUDA migration path of Mac-only runtime experience were never
surveyed.

## What Changes

- A dated survey page, `docs/research/workstation/2026-12-18-local-model-survey-at-96gb.md`,
  records the wider survey: memory arithmetic for 32 to 96 GB, the scenario map with its gaps,
  candidate models in each scenario whose weights fit at most 96 GB with their evidence status,
  licence, runtime on this host and runtime on a CUDA single GPU, and what to measure next.
- `catalog/capabilities.toml` declares the scenarios the survey found without an entry, each
  `omitted` with its reason: `speech-to-speech`, `speech-translation`, `image-perception`,
  `video-editing`, `3d-generation`, `time-series-forecasting` and `tabular-prediction`.
- The capability reference index, the workstation research index and the roadmap status record
  the new page and the new omitted scenarios.
- No chosen model, alternative, evaluation, script, runtime or consumer changes.

## Capabilities

### New Capabilities

None: a pure documentation and catalog change; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- Documentation and `catalog/capabilities.toml` only. `local-models doctor` reads the new omitted
  entries without a pin, and no evaluation or model file changes.
