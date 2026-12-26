## Why

The Dory 2.0-4B GGUF on disk did not load on the installed `llama-server` 1.2.0 (build 13368),
which answered `unknown model architecture: 'dory2'` on 2026-12-24. The upstream draft pull
request ggml-org/llama.cpp#32766 adds that architecture. On 2026-12-26 the branch was built on
this host and the model loaded and answered three smoke prompts in a host ticket.

## What Changes

- A research page records the build of the Dory 2.0 support branch, the smoke run with its
  ticket times, load time, resident size, tokens a second and the three answers.
- The text-generation reference page records the result and links the page; the research
  indexes and the changelog name it.

## Capabilities

### New Capabilities

None: a record of one measurement; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/text-generation/2026-12-26-dory2-4b-llama-smoke.md`, new
- `docs/research/text-generation/README.md`, `docs/research/README.md`
- `docs/reference/capabilities/text-generation.md`, `CHANGELOG.md`
