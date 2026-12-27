## Context

The 2026-12-26 record `docs/research/text-generation/2026-12-26-dory2-4b-llama-smoke.md` measured
three `llama-smoke` prompts at a 700-token cap on the fork build of `shan18/llama.cpp`
`nemotron-academia`; the math and code prompts ended at the cap. The model is not in
`catalog/models.toml` (the 12-27 retrospective records the omission as a decision taken under
delegation and lists adding it as waiting on the owner).

## Goals / Non-Goals

**Goals:** record one rerun at a 2,048-token cap on the same build and model, with its evidence
path, and update the reference page and indexes to point at it.

**Non-Goals:** changing the catalog; a scored evaluation; a new build; changing the 2026-12-26
page, which stays the record of that run.

## Decisions

- **A separate dated page.** The 2026-12-26 page is the record of that run; the rerun is a new
  page linked from the same indexes, as the other dated measurements are.
- **Same script, one new flag.** `build/runtime/work/dory2-smoke/smoke_long.py` is `smoke.py`
  plus `--max-tokens`; the three prompts, sampling and server flags are unchanged, so the two
  runs compare case by case.
- **Throughput from wall time.** The report has no server timings; the page states generation
  tokens over wall seconds.

## Risks / Trade-offs

- One run at one cap per case; the page says so under Limits and unproved.
