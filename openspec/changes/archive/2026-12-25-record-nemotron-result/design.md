## Context

The Nemotron tier package is served by `llama-server` 1.2.0 (build 13368, commit 7b923e60a) as
GGUF Q4_0 (67.1 GiB) plus its BF16 mmproj (1.6 GiB). The host's memory guard refuses a load
unless the package files plus 8 GiB fit in the memory `vm_stat` shows available. On 2026-12-24 the
scored answers ran in one ticket. Three later long-context attempts each failed before any
prompt was measured.

## Goals / Non-Goals

**Goals:** record what the package has measured on this host, with its evidence, and name what
has not been measured.

**Non-Goals:** changing the chosen model; measuring anything new; retrying the two evaluations,
which remain queued for a memory window.

## Decisions

- **One page records the attempts as well as the results.** The three failed long-context
  attempts are evidence about the host's memory limit, and the reference page's claim that the
  package has not been measured beyond the smoke is wrong without the scored result.
- **The reasoning-level evaluation is listed as not run.** No evidence exists for it, so the
  page names it under unproved rather than leaving it out.

## Risks / Trade-offs

- The scored result rests on one run of four prompts at the rubric's ceiling, as the Qwen4
  comparison did; it does not separate quality between packages.
