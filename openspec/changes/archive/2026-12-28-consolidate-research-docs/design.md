## Context

After the 2026-12-28 layout change, candidate research lives under
`docs/research/capabilities/<capability>/` but is still split by the date of the survey that
named it, and the data-department scenario has two dated surveys, the second describing what it
adds. The owner asked for the ideal end state: current pages without date prefixes or
intermediate process. Dated measurement records are evidence and stay.

## Goals / Non-Goals

**Goals.** One current candidate page per capability, one current survey per scenario, no date
prefix on those pages, no "what this round added" sections, links and indexes updated.

**Non-Goals.** Merging dated measurement records; changing any number or candidate; adding or
removing capabilities; changing the catalog.

## Decisions

- **Candidate pages are current, not dated.** One `candidates.md` per capability merges every
  dated candidate page for it, deduplicating rows and notes. The page states the API read dates
  in its sources line. The old dated files are removed; Git keeps them.
- **Scenario surveys are current.** One `survey.md` per scenario. The quant-finance page is
  renamed; the data-department page merges the 2026-12-27 and 2026-12-28 pages into one map of
  the department's verticals, standard components, operations, query authoring, analytics,
  standards, licences, memory and unproved limits.
- **Measurement records stay dated.** A dated page that reports a run on this host is evidence;
  it keeps its date and stays linked from its capability index.
- **Capability and scenario indexes** list the current pages first and the dated records after.
- **Decision record DR-0003** records the split between current research and dated evidence and
  amends DR-0002's dated-page statement for candidate pages and surveys.

## Risks / Trade-offs

- Removing dated candidate pages breaks links to them; every link is rewritten to the merged
  page, and Git keeps the old files.
- A merged page can hide which survey named a row; the sources line names the surveys and read
  dates, and each table keeps its section heading.
- Dated measurement pages still carry dates in their names; that is the deliberate evidence
  boundary.
