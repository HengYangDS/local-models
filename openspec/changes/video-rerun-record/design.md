## Context

The ltx-2-mlx interpreter under `build/evidence/video/ltx-2-mlx/.venv` was rebuilt at its
current path on 2026-12-17, after the 2026-12-09 video measurements; the reference page kept
that as an unproved limit. On 2026-12-29 the default `generate` run (LTX-2.3, distilled
pipeline, six prompts at 768×512, the first prompt repeated, then the first prompt at
1280×704) ran again with the same weights, text encoder, code commit and seed in one host
ticket.

## Goals / Non-Goals

**Goals:** record the re-run in a dated research page, update the reference page, and state
what the re-run did and did not cover.

**Non-Goals:** re-running LTX-2.5, the 8-second and 16-second clips, the judge or the
listening step; changing the chosen models or the script; comparing wall-clock time across
tickets.

## Decisions

- **The new figures are a single observation, not a comparison.** The evidence rules compare
  wall-clock time only within one ticket, so the page reports the 2026-12-29 numbers alone.
- **The same-seed repeat is checked by hash.** `ocean-repeat` has the same sha256 as `ocean`,
  which adds one more repeat to the three the 2026-12-09 batch recorded.

## Risks / Trade-offs

- LTX-2.5, the 8-second clips and the judge and listening steps were not re-run; the page
  says so rather than implying the whole evaluation was repeated.
