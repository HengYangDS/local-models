## Why

On 2026-12-18 the two GGUF tier packages downloaded that day, `qwen4-35b-a3b-q8` (32 to 64 GB)
and `nemotron-3.5-super-vl-120b-a12b-q4-0` (64 to 96 GB), were loaded once each with
`llama-server` 1.2.0 through `local-models eval text-generation llama-smoke`. The evidence is in
`build/evidence/text-generation/`, which is ignored and never committed. Several tracked pages
still say the packages have not been loaded or measured: the 2026-12-18 survey at 96 GB, the
text-generation reference page, the research index and the roadmap status.

## What Changes

- A dated research record, `docs/research/text-generation/2026-12-18-tier-packages-llama-smoke.md`,
  states the run conditions, memory and throughput of both runs and what they do and do not show,
  and cites both evidence files.
- `docs/research/text-generation/README.md` lists the new record.
- The 2026-12-18 survey at 96 GB, the text-generation reference page and the roadmap's 12-18
  status stop saying the tier packages are unmeasured and point to the record.

## Capabilities

### New Capabilities

None: a pure documentation change; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- Documentation and research pages only; no code, catalog, evaluation or model changes.
- Out of scope: deeper evaluation (longer context, reasoning levels, scored quality), any change
  to the chosen model or the catalog, and the measurement script itself.
