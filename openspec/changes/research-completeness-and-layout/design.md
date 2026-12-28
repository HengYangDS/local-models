## Context

Two dated surveys already map scenarios to capabilities: quant finance (2026-12-26) and the
data department (2026-12-27). The owner found the second incomplete after reading the
department's charter and organisation model, and named the standard-component family
(Grafana, Airflow, Kubernetes, Ansible) as missing. A scan of the Hugging Face API on
2026-12-28 found that family: Grafana Labs' 27B o11y vision-language model and its judge
models, PromQL fine-tunes from 0.35B to 1.7B, LogQL fine-tunes from 8B to 12B, Kubernetes
triage and operator models from 0.13B to 4B, Ansible, Terraform, Airflow and dbt fine-tunes from
1.5B to 35B, Sigma/SIEM models, and Datadog's Toto 2.0 family.

The repository has grown by appending capabilities and research pages: 42 capabilities, 33
research directories, and a root research index that repeats every page already listed by each
capability's README. The owner asked for MECE, SSOT and DRY, allowing breaking changes.

## Goals / Non-Goals

**Goals.** One survey that answers the standard-component question and completes the
data-department map; one capability per effect rather than per tool; one navigation owner per
directory; one owner for candidate-survey method; every research page reachable from exactly
one index.

**Non-Goals.** Downloading or measuring any model; changing a chosen model or a consumer;
editing the dated 2026-12-26 or 2026-12-27 pages; keeping the HTML artifact in Git; adding a
capability for each named tool.

## Decisions

- **Group research by axis.** Capability research, scenario research and workstation records
  are different axes and get different parents. The root index lists the axes; each directory's
  README lists its own pages. This removes the duplicated page list.
- **No capability per tool.** A capability is the effect for the caller, not the tool. The
  standard-component models map to existing effects: query languages to `query-authoring`
  (renamed from `text-to-sql`), configuration to `code-completion`, alert and log labels to
  `text-classification`, incident explanations to `text-generation`, schema matching to
  `entity-resolution`, spreadsheet policies to `policy-learning`, and forecasting to
  `time-series-forecasting`.
- **`query-authoring` is one effect.** Writing SQL, PromQL or LogQL from a question over a
  schema or catalogue is the same job with a different language; the candidate pages carry the
  per-language rows. The rename is breaking and carried through catalog, research and links.
- **`code-completion` broadens.** Its effect becomes writing or completing code or
  configuration for a named tool; this covers Kubernetes manifests, Ansible playbooks,
  Terraform modules, Airflow DAGs and dbt models without a capability per tool. It stays
  `omitted` for the existing reason: coding agents write code today.
- **Candidate survey method has one owner.** `docs/governance/surveys.md` holds the API sources,
  licence categories and tier arithmetic; dated pages keep their own read dates and limits and
  link the method.
- **The catalog owns capability status.** The reference index points to the catalog instead of
  repeating its omitted list.

## Risks / Trade-offs

- The rename breaks inbound links to `text-to-sql`; Git history and the changelog keep the old
  name, and the new research page states the rename.
- The long-tail models are mostly community LoRAs with low download counts and unverified
  quality; the survey says so and does not present them as qualified.
- Grouping research adds one directory level; relative links change across the research tree and
  are checked by the Markdown link gate.
- The 2026-12-28 survey overlaps the 2026-12-27 page; both are dated records, and the new page
  names what it adds rather than rewriting the old one.
