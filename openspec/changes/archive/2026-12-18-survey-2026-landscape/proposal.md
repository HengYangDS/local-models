# Proposal

## Why

The 2026-12-18 survey of local models at 96 GB was written from the earlier, consumer-driven
surveys and listed candidates from 2024 and 2025 only. Later the same day the owner asked for a
comprehensive survey that leaves no scenario out (time-series forecasting included), gave two
deployment targets (a shared 128 GiB Mac and a single 96 GB CUDA card), asked for models in the
32 to 64 GB and 64 to 96 GB weight tiers to be downloaded, and set one rule: when a newer model
supersedes an older one, the older retires. A sweep of Hugging Face on 2026-12-18 found the 2026
releases; the two 2025 models downloaded for the tiers (`gpt-oss-120b`, `GLM-4.5-Air`) have no
successor in their own line that fits 96 GB, but the 2026 generation supersedes them in their
tiers.

## What Changes

- Rewrite `docs/research/workstation/2026-12-18-local-model-survey-at-96gb.md` around the 2026
  sweep: method and limits of the sweep, the memory model, a scenario map that matches the 33
  catalog capabilities, 2026 candidates per scenario with tier and licence, the retirement rule
  and the retired 2025 candidates, the two 2026 tier packages now on disk, and what to measure
  next.
- Retire the two downloaded 2025 packages (their files move to the Trash, outside the
  repository and outside the catalog).
- Register the two 2026 tier packages in `catalog/models.toml` and `catalog/weights/`, pinned to
  the Hugging Face revision they were downloaded from:
  - `qwen4-35b-a3b-q8` from `ggml-org/Qwen4-35B-A3B-GGUF` (32 to 64 GB tier, Apache-2.0)
  - `nemotron-3.5-super-vl-120b-a12b-q4-0` from
    `ggml-org/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-GGUF` (64 to 96 GB tier, OpenMDW-1.1)
- Add the `llama-cpp` command runtime (`/opt/homebrew/bin/llama-server`) to
  `catalog/runtimes.toml`, the runtime these GGUF packages run on.
- Update the 12-18 status in `docs/plans/2026-12-14-local-models-roadmap.md` and the capability
  index pointer to name the 2026 candidates and the new measurement order.
- No chosen model, capability status, evaluation script or consumer changes.

## Capabilities

### New Capabilities

None: documentation and catalog data; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- Documentation, `catalog/models.toml`, `catalog/runtimes.toml` and two new weight records under
  `catalog/weights/`. `local-models doctor` now checks the `llama-cpp` path exists.
