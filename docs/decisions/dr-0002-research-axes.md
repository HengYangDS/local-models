---
subject: local-models:decision:research-axes
role: decision
state: canonical
decision_id: DR-0002
decision_status: accepted
date: 2026-12-28
relations: {}
---

# DR-0002: Research Is Grouped by Axis

Purpose: preserve why research is grouped under capabilities, scenarios and workstation, and why
two capabilities changed name or scope, in English, with one index per directory.

## Context

The 2026-12-16 layout ([DR-0001](dr-0001-capability-layout.md)) put every capability's research in
`docs/research/<capability>/` and scenario surveys beside them. By 2026-12-28 the directory held
31 capability directories, two scenario directories and the workstation record in one namespace,
and the root research index listed every page that each capability's README already listed. The
owner asked for MECE, SSOT and DRY, with breaking changes allowed, and asked for a survey of
models trained for standard components (Grafana, Kubernetes, Ansible, Airflow and others). Those
models span several tools and query languages and did not fit a capability per tool.

## Decision

- Research has three axes under `docs/research/`: `capabilities/<capability>/`,
  `scenarios/<scenario>/` and `workstation/`. Each directory has one README; the root index
  lists the three axes, not every page.
- A capability is the effect for the caller, not the tool. Models for PromQL, LogQL, SQL dialects
  and Flink SQL belong to `query-authoring`; models for Kubernetes, Ansible, Terraform, Airflow
  and dbt configuration belong to `code-completion`; alert and incident labels belong to
  `text-classification`; root-cause explanations and standard-format messages belong to
  `text-generation`; schema matching belongs to `entity-resolution`; spreadsheet policies belong
  to `policy-learning`; the Toto 2.0 family belongs to `time-series-forecasting`.
- `text-to-sql` is renamed to `query-authoring` (breaking), and `code-completion`'s effect
  broadens from an editor to code or configuration for a named tool.
- `docs/governance/surveys.md` owns the candidate-survey method; dated candidate pages keep
  their read dates and limits and link it.
  Amended 2026-12-28: candidate pages and scenario surveys are current undated pages; see
  [DR-0003](dr-0003-current-research-and-records.md).
- The catalog owns capability status; the reference index does not repeat its omitted list.

## Alternatives Rejected

- One capability per tool (Kubernetes, Ansible, Terraform, Prometheus): the effect would name the
  tool, not the caller's result, and the list would grow with every tool.
- Keeping the flat research namespace and a generated root index: the index would still be a
  second copy of the directory READMEs; the axis is the user-visible grouping that was missing.

## Consequences and Boundary

- Breaking links to `docs/research/<capability>/` and to `text-to-sql`; Git history keeps the old
  paths, and the 2026-12-27 survey keeps its findings with a one-line rename note.
- A new capability's research goes under `docs/research/capabilities/<capability>/`; a scenario
  survey goes under `docs/research/scenarios/<scenario>/`.
- Revisit if a scenario needs its own directories beyond a survey, or if an effect cannot be
  named without a tool.

## Evidence and Revisit

The change is `openspec/changes/archive/2026-12-28-research-completeness-and-layout/`.
