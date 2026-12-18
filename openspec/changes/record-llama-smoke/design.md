# Design

## Context

`local-models eval text-generation llama-smoke <model>` (landed in `llama-cpp-smoke`, archived
2026-12-18) ran once for each of the two tier packages on 2026-12-18, each in its own host
ticket, exit 0, no watchdog stop. It wrote one JSON summary, one JSONL row file and the server
log per run under `build/evidence/text-generation/`. Those files are ignored by Git; the numbers
must last in `docs/` with the evidence paths cited (evidence rule "A number has a file").

## Goals / Non-Goals

Goals:

- One dated research page holds the measurements, the conditions and the limits of what they
  show; every number in it names its evidence file or is arithmetic from fields in it.
- Pages that say the packages are unmeasured now say what was measured and link the record.

Non-Goals:

- Scoring the four answers or comparing them with the Ollama Q4_K_M package.
- Changing a catalog entry, a chosen model or any code.

## Decisions

- **D1 — Numbers live on the dated research page; the survey and the reference page summarize
  and link.** The survey page names the result in one or two sentences and the reference page
  gets the headline figures under "Measured on this host", as it does for the Ollama runs; the
  per-case tables stay on the research page.
- **D2 — The two runs are reported as two observations, not a comparison.** The evidence rules
  compare only runs made back to back in one host ticket. The runs were two tickets separated by
  a 1 minute 40 second host-admission wait, so the page says so and compares nothing.
- **D3 — No spec delta.** `.openspec.yaml` sets `skip_specs: true`; no requirement or capability
  changes.

## Risks / Trade-offs

- The evidence files are not committed; if `build/evidence/` is cleared the cited paths no
  longer resolve. That is the repository's existing evidence contract; the record keeps the
  numbers and the paths.

## Migration Plan

Write the pages on the Change's lane, run `mise run check`, then archive and land through the
usual ETHOS lifecycle.

## Open Questions

None.
