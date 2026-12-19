## Why

The `llama-reasoning` run of `qwen4-35b-a3b-q8` on 2026-12-19
(`build/evidence/text-generation/llama-reasoning-qwen4-35b-a3b-q8-20261218-235415.json`)
answered `xhigh`, `high` and `low`, and the `off` request failed with HTTP 500. The server log
shows the Qwen4 chat template raising "Conflicting thinking settings: enable_thinking=true with
reasoning_effort=off": the request sent only `reasoning_effort`, and llama-server's default
`--reasoning auto` passed `enable_thinking: true` itself.

## What Changes

- Each level sends `enable_thinking` with `reasoning_effort`: `false` for `off`, `true` for every
  other level, which is the pair the template accepts.

## Capabilities

### New Capabilities

None: a fix to one evaluation script; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/capabilities/text_generation/scripts/llama_reasoning.py`
- `tests/capabilities/text_generation/test_llama_reasoning.py`
- `tests/capabilities/text_generation/test_llama_smoke.py`
