# Proposal

## Why

On 2026-12-18 the repository downloaded and registered two GGUF packages for the 32 to 64 GB and
64 to 96 GB tiers, `qwen4-35b-a3b-q8` and `nemotron-3.5-super-vl-120b-a12b-q4-0`, both on the
`llama-cpp` runtime. The owner will measure them when host memory pressure is low. The
text-generation evaluations start an Ollama request or read a running Ollama server; none starts
`llama-server` on a GGUF file from the catalog, so the two packages cannot be measured through
`local-models eval`, and nothing stops a measurement when the host's memory lines are crossed.

## What Changes

- Add `llama-smoke`, a heavy evaluation of the text-generation capability whose script
  `llama_smoke.py` starts the installed `llama-server` on a catalog model whose runtime is
  `llama-cpp`: it resolves the package's GGUF files, waits until `/health` is ready and `/props`
  names that package, asks the same four prompts and thinking flags as the Ollama smoke script
  through `/v1/chat/completions`, prints load time, token counts, throughput and resident size,
  appends one JSONL row per case and writes a summary JSON and a server log named by the UTC
  start time under `build/evidence/text-generation/`, and stops the server's process group when
  swap or pressure reaches the host's stop line.
- Move `stop_group` from `video_generation/scripts/process_group.py` and the memory stop-line
  rule from `video_eval.py` into `local_models.core.host` as `stop_group` and
  `memory_stop_reason`, so both heavy scripts import one copy of each; `video_eval` imports both
  from there and `process_group.py` is removed.
- Mention the evaluation in the text-generation capability page.

## Capabilities

### New Capabilities

None: an evaluation script and a shared helper move; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/capabilities/text_generation/scripts/llama_smoke.py` (new) and
  `src/local_models/capabilities/text_generation/__init__.py`.
- `src/local_models/core/host.py`, `src/local_models/capabilities/video_generation/scripts/video_eval.py`
  (import), `src/local_models/capabilities/video_generation/scripts/process_group.py` (removed).
- `tests/capabilities/text_generation/test_llama_smoke.py` (new), `docs/reference/capabilities/text-generation.md`.
