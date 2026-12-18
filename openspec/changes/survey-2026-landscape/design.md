# Design

## Context

See proposal.md - Why. This change records the 2026 landscape, moves two downloaded packages to
the 2026 generation and registers them; it changes no executable behaviour and no chosen model.

## Goals / Non-Goals

- Goal: one survey page a reader can use, for every catalog capability, to see what runs at at
  most 96 GB as of 2026-12-18, which 2026 model supersedes which 2025 one, and which two tier
  packages are on disk to measure.
- Non-goal: measuring the tier packages (the host's memory rules keep GPU work out for now),
  changing any capability's chosen model, or adding capabilities.

## Decisions

- **One page, revised on its own date.** The survey page keeps its path and subject and is
  rewritten in place on 2026-12-18; the earlier version stays in git history. Two pages of the
  same date on the same subject would duplicate the scenario map.
- **Sweep evidence.** The sweep is a Hugging Face API query of 95 organisations and 317 search
  terms on 2026-12-18; its raw output is in the ignored `build/evidence/landscape-2026-12-18/`
  (`sweep.log`, `orgs.json`, `terms.json`, `summary.txt`). The page cites that path; figures
  are the published metadata (created date, parameter count, licence, file sizes), not
  measurements.
- **Retirement rule.** A downloaded or listed model retires when a newer release supersedes it
  in the same tier and role. Judging supersession uses the publisher's own line first (a newer
  generation from the same publisher), otherwise the vendor-published benchmark and release
  date of a newer same-class model. Retirement is a judgement about published facts, never a
  claim measured on this host; the page says so.
- **Tier picks.** One package per requested tier, from the newest generation that the installed
  `llama.cpp` 1.2.0 loads (`qwen4exp`, `nemotron_h_moe` are in its architecture list) and whose
  licence is open: `Qwen4-35B-A3B-Q8_0` (45.6 GiB, Apache-2.0, the chosen text model at higher
  precision) in the 32 to 64 GB tier, and `NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-Q4_0` with
  its BF16 mmproj (68.8 GiB, OpenMDW-1.1, 124.5B total) in the 64 to 96 GB tier. GGUF comes
  from `ggml-org`, the llama.cpp maintainers' org, which also publishes the official
  `Step-3.7-Flash` GGUF shape (first-party conversion by the model vendor where it exists).
- **Retired weights.** The two 2025 packages were never measured and no catalog entry or
  consumer names them. Moving them to the Trash (recoverable) and not adding catalog entries is
  the smallest retirement; the page records their source revisions and sizes.
- **Catalog entries.** Each new package is a `Model` with `runtime = "llama-cpp"`, `id` equal to
  the local file name stem, the pinned revision and the licence, plus a `catalog/weights/`
  record of every downloaded file's size and SHA-256, so `local-models verify` checks them.

## Risks / Trade-offs

- [A reader treats the retirement judgement as a measured result] -> every retirement row says
  on what public basis it rests and that nothing here was measured.
- [A model card or later release changes the ranking] -> the page is dated and names the sweep
  date; the next dated survey repeats the sweep.
- [The retired packages are wanted later] -> they are in the Trash, recoverable; the page names
  their revisions so they can be fetched again.
- [The Nemotron licence (OpenMDW-1.1) is not Apache-2.0] -> recorded as published in the
  catalog entry and the survey; the page notes the check a delivery must make.

## Migration Plan

Documentation and catalog data only; revert the commit to undo. Weight files live outside the
repository (under ignored `build/`); the retired ones are in the Trash.
