# Data-department model survey

## Why

The 2026-12-26 quant-finance survey covers the research, trading and compliance sides of a
quant department. The owner read the data-department repositories
(`~/projects/data-department-recruitment`, `~/projects/data-department-work-guidelines`) and
found the survey incomplete: the department's charter and organisation model define a wider
scope, bringing information collection, development and production, platform engineering,
infrastructure and the production-operation practice (data quality checks, releases, run
calendars, monitoring, incident review) that the survey does not map. The owner also named
production operations as a missing scenario on the reference page.

## What Changes

- A new dated research page `docs/research/data-department/2026-12-27-data-department-model-survey.md`
  maps the data department's scope (three cross-cutting functions and six verticals, plus the
  production-quality practice) to model kinds and open-weight candidates on one RTX 6000 Pro
  card, links the capability research pages the 2026-12-26 survey already wrote, and names what
  is unproved.
- Three new omitted capabilities in `catalog/capabilities.toml`: `text-to-sql`,
  `entity-resolution` and `web-extraction`. Each gets a research directory with an index and a
  dated candidate page `2026-12-27-data-department-candidates.md`. No model is chosen or
  installed.
- A dated candidate page for log anomaly and log parsing under the existing `anomaly-detection`
  capability, which already names the effect of flagging abnormal events.
- `docs/research/README.md` gains a `data-department` scenario line and links the new capability
  pages; `docs/reference/capabilities/README.md` and `CHANGELOG.md` list the new capabilities.

## Capabilities

### New Capabilities

None: catalog entries and dated research pages; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `catalog/capabilities.toml`
- `docs/reference/capabilities/README.md`
- `docs/research/README.md`
- `docs/research/data-department/` (new)
- `docs/research/text-to-sql/` (new)
- `docs/research/entity-resolution/` (new)
- `docs/research/web-extraction/` (new)
- `docs/research/anomaly-detection/2026-12-27-data-department-candidates.md` (new) and its index
- `CHANGELOG.md`
