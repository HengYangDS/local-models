# Consolidate research into current pages

## Why

The 2026-12-28 survey and layout change left candidate research split across dated pages, one per
survey round (`2026-12-26-quant-finance-candidates.md`, `2026-12-27-data-department-candidates.md`,
`2026-12-28-...`), and scenario surveys split by date with sections that describe what each round
added. The owner read these pages and said the date prefixes and the intermediate process do not
match the ideal end state and docs best practice. A reader should find, for a capability, one
current page of candidates, and for a scenario, one current survey; the dated measurement
records stay as evidence.

## What Changes

- **BREAKING** Each capability with candidate research gets one `candidates.md` (no date
  prefix), merging every dated candidate page for that capability, with one set of notes and a
  short sources line. The dated candidate pages are removed; Git keeps their history.
- **BREAKING** Each scenario gets one `survey.md` (no date prefix): the quant-finance survey and
  one merged data-department survey built from the 2026-12-27 and 2026-12-28 pages. Sections
  that described what a round added or renamed are folded into the current text.
- Dated measurement records under `docs/research/capabilities/` stay as they are: they are the
  evidence behind the numbers and keep their dates.
- Capability and scenario indexes link the current pages; reference pages and cross-links are
  updated. A decision record states the split between current research and dated evidence.
- The changelog and the research index describe the two kinds.

## Capabilities

### New Capabilities

None: dated research pages; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/*/candidates.md` (new) and removed dated candidate pages
- `docs/research/scenarios/quant-finance/survey.md` and `docs/research/scenarios/data-department/survey.md` (new) and removed dated surveys
- `docs/research/capabilities/*/README.md`, `docs/research/scenarios/*/README.md`
- `docs/research/README.md`, `docs/reference/capabilities/*.md`, `docs/README.md`
- `docs/decisions/dr-0003-current-research-and-records.md` (new)
- `CHANGELOG.md`
