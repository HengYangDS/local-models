# Design: quant-capability research split

## Context

After the 2026-12-26 quant-finance capabilities change, six new capabilities have candidate
pages under `docs/research/<capability>/`. Four existing omitted capabilities the survey
names still have their candidate tables only inside the scenario page: translation (A4),
time-series forecasting (E1 to E3), tabular prediction (F1) and safety filtering (J).

## Goals / Non-Goals

**Goals.** Each of the four gets an index and a dated candidate page; the survey links the
pages instead of repeating their rows; the research index lists them.

**Non-goals.** Changing a catalog entry; moving the candidate tables of chosen capabilities
(their rows stay in the scenario page because those capabilities already have their own
research and reference pages); measuring or installing anything.

## Decisions

- **Move, do not copy.** The tables leave the survey and appear once in the capability page,
  following the six capability pages added earlier the same day.
- **Same page naming.** Each page is `2026-12-26-quant-finance-candidates.md` with the
  subject `local-models:research:<capability>:2026-12-26-quant-finance-candidates`.
- **What stays in the survey.** Section headings stay as pointers; notes that belong to a
  capability move with its table, and the scenario-level notes (licence red lines, memory
  tiers) stay.

## Risks / Trade-offs

- The survey's section numbering E1 to E3 collapses to one E pointer; the scenario map's
  section reference changes to "E, F1 to F2".
- The four pages restate no host measurement; they carry only the published metadata the
  survey recorded.

## Open Questions

- None.
