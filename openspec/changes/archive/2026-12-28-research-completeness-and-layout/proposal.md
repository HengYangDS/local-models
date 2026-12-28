# Research completeness and layout

## Why

The 2026-12-27 data-department survey mapped the department's verticals to capabilities but did
not survey the long tail of models trained for standard components and their languages:
Grafana, Prometheus/PromQL, Loki/LogQL, Kubernetes, Ansible, Terraform, Airflow, dbt, Flink SQL,
Sigma/SIEM, and the SRE/on-call assistants around them. The owner asked whether that family is
broader than the survey showed, and asked for Text2SQL, monitoring and alerting, analytics and
every data-department domain to be surveyed completely. The owner also asked that the repository
itself be reorganised for MECE, SSOT and DRY, with breaking changes allowed.

## What Changes

- A new dated survey
  `docs/research/scenarios/data-department/2026-12-28-platform-and-operations-model-survey.md`
  covers the standard-component model family, observability (queries, dashboards, alerts,
  incidents), infrastructure and pipeline configuration, Text2SQL and SQL dialects, analytics,
  data quality, schema matching, regulated formats, and every data-department vertical.
- **BREAKING** `text-to-sql` becomes `query-authoring`: one capability for writing a query in a
  query language from a question, covering SQL dialects and monitoring/log query languages. Its
  research directory moves and gains a dated page for the new query-language candidates.
- **BREAKING** `code-completion`'s effect broadens from editor completion to writing code or
  configuration for a named tool, so Kubernetes, Ansible, Terraform, Airflow and dbt candidates
  map to it instead of inventing one capability per tool.
- New dated candidate pages under existing capabilities: `code-completion` (infrastructure and
  pipeline configuration), `text-classification` (alert triage, incident classification, log and
  data-quality labels), `text-generation` (root-cause explanations, ISO 20022 and FHIR),
  `entity-resolution` (schema matching), `policy-learning` (spreadsheet agents) and
  `time-series-forecasting` (the Toto 2.0 family).
- **BREAKING** Research pages are grouped by axis: `docs/research/capabilities/<capability>/`,
  `docs/research/scenarios/<scenario>/`, and `docs/research/workstation/`. The root research
  index lists the three axes, not every page; each directory keeps its own README.
- `docs/governance/surveys.md` becomes the one owner of candidate-survey method and licence
  categories; candidate pages link it instead of repeating the tier arithmetic.
- `docs/reference/capabilities/README.md` stops enumerating the catalog's omitted capabilities;
  the catalog is the whole record, and the research index links their pages.
- A decision record records the research-axis layout and the capability-taxonomy change.

## Capabilities

### New Capabilities

None: catalog entries and dated research pages; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `catalog/capabilities.toml`
- `README.md`, `AGENTS.md`, `CHANGELOG.md`
- `docs/README.md`, `docs/reference/capabilities/README.md`
- `docs/research/**` (moves, new pages and indexes)
- `docs/governance/surveys.md` (new)
- `docs/decisions/dr-0002-research-axes.md` (new)
- `openspec/changes/research-completeness-and-layout/`
