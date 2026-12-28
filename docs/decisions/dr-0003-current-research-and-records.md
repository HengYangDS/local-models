---
subject: local-models:decision:current-research-and-records
role: decision
state: canonical
decision_id: DR-0003
decision_status: accepted
date: 2026-12-28
relations: {}
---

# DR-0003: Current Research Pages and Dated Records

Purpose: preserve why candidate research and scenario surveys carry no date prefix while
measurement records keep theirs.

## Context

After the 2026-12-28 layout change, candidate research was still split by survey round
(`2026-12-26-quant-finance-candidates.md`, `2026-12-27-data-department-candidates.md`,
`2026-12-28-...`), and the data-department scenario had two dated surveys, the second describing
what it added. The owner said the date prefixes and intermediate process do not fit the ideal
end state or documentation practice: a reader should find one current page per capability and
per scenario. Dated measurement records are evidence and stay.

## Decision

- One `candidates.md` per capability merges every candidate list for that capability; one
  `survey.md` per scenario merges the scenario's surveys. Neither carries a date in its name;
  the page names the API read dates in its text.
- A dated page that reports a run on this host is evidence; it keeps its date and is listed
  under its capability index after the current pages.
- The root research index describes the two kinds and does not list every page.

Amended 2026-12-28: measurement records keep their date in the title, not in the file name;
see [DR-0004](dr-0004-file-names-carry-no-date.md).

## Alternatives Rejected

- Keeping the dated candidate pages: a reader of one capability had to open several pages and
  read what each round added.
- Merging measurement records too: they are the evidence behind a number and their dates are
  part of the record; Git and `build/evidence/` keep them.

## Consequences and Boundary

- Links to dated candidate and survey pages move to the merged pages; Git keeps the old files.
- A new survey updates the current page rather than adding another dated one.

## Evidence and Revisit

The change is `openspec/changes/consolidate-research-docs/`.
