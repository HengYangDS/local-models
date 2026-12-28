---
subject: local-models:research:data-department:2026-12-28-platform-and-operations-model-survey
role: research
state: canonical
relations:
  informs:
    - ../../../reference/capabilities/README.md
    - 2026-12-27-data-department-model-survey.md
---

# Platform, operations and analytics models for the data department (2026-12-28)

This page answers the question left open by the
[2026-12-27 data-department survey](2026-12-27-data-department-model-survey.md): are there open
small models trained for standard components — Grafana, Prometheus, Loki, Kubernetes, Ansible,
Terraform, Airflow, dbt, Kafka, SIEM — and for the rest of the department's domains? Yes. The
Hugging Face API read on 2026-12-28 returns a long tail of fine-tunes for almost every one of
these tools and languages, from 0.13B to 35B parameters, and two vendor families: Grafana
Labs' `o11y-1-flash` (27.78B vision-language model for dashboards, queries and incidents),
with its `gavel-1` judge models, and Datadog's Toto 2.0 forecasting family. Almost all other
entries are community LoRAs or fine-tunes with low download counts and no vendor backing.

The 2026-12-27 page mapped the department's six verticals and three cross-cutting functions to
capabilities. This page completes that map for platforms, operations, query languages,
analytics and standard formats, and adds candidates the previous page did not have for
monitoring and alerting, infrastructure and pipeline configuration, and query authoring in
PromQL, LogQL and SQL dialects.

No new host run was made: parameter counts and licences are API metadata, and every memory
figure is an estimate from the parameter count.

## Scope and method

- **Target.** The same one RTX 6000 Pro (96 GB, Blackwell) and three tiers (at most 32 GB, 32 to
  64 GB, 64 to 96 GB). Tier arithmetic is in the
  [survey method](../../../governance/surveys.md#memory-tiers); the 2026-12-26 survey's section M
  holds its workload sets.
- **Inclusion.** Open-weight models and open-source libraries for the department's work,
  including the tools and languages it configures. Closed models and hosted APIs are left out.
- **Sources.** Parameter counts, licences, creation dates and download counts come from the
  Hugging Face API read on 2026-12-28; library licences, stars and last push come from the
  GitHub API on the same day. The shared method is in the
  [survey method](../../../governance/surveys.md).
- **Limits.** A model the searches did not return is not covered. Publisher benchmark results
  are not host evidence.

## A. Taxonomy change

The 2026-12-28 survey renames and broadens two capabilities instead of adding one per tool:

- **Breaking: `text-to-sql` is now `query-authoring`.** One capability covers writing a query
  in a query language from a question over a schema or catalogue: SQL and its dialects,
  PromQL and LogQL. Its candidates are on the
  [query-authoring pages](../../capabilities/query-authoring/README.md).
- **Breaking: `code-completion` covers configuration too.** Its effect becomes writing or
  completing code or configuration for a named tool, so Kubernetes, Ansible, Terraform,
  Airflow and dbt candidates map to it; it remains `omitted` because coding agents write this
  today.
- Everything else maps to existing effects: alert and incident labels and data-quality
  verdicts to `text-classification`; root-cause explanation, Sigma detection rules and
  standard-format messages to `text-generation`; schema matching to `entity-resolution`;
  spreadsheet agents to `policy-learning`; Toto 2.0 to `time-series-forecasting`. No
  capability is added for a tool.
- The catalog still lists 42 capabilities.

## B. Standard components: the map

| Component or standard            | What the models do                                     | Capability                                                  | Candidates                                          |
| -------------------------------- | ------------------------------------------------------ | ----------------------------------------------------------- | --------------------------------------------------- |
| Grafana, Prometheus, PromQL      | write queries, build dashboards, investigate incidents | `query-authoring`, `text-generation`                        | `grafanalabs/o11y-1-flash`; three PromQL fine-tunes |
| Loki, LogQL                      | write log queries                                      | `query-authoring`                                           | three LogQL fine-tunes                              |
| Kubernetes                       | kubectl help, triage, root-cause analysis, cost audit  | `code-completion`, `text-classification`, `text-generation` | six Kubernetes fine-tunes                           |
| Ansible, Terraform, Airflow, dbt | write configuration and pipeline definitions           | `code-completion`                                           | ten configuration fine-tunes                        |
| Flink SQL, ClickHouse            | SQL dialect authoring                                  | `query-authoring`                                           | four dialect candidates                             |
| Kafka, on-call SRE               | alert triage, SRE answers                              | `text-classification`, `text-generation`                    | Kafka SRE and on-call classifiers                   |
| SIEM, Sigma rules                | write detection rules, triage SOC alerts               | `text-generation`                                           | one Sigma-rule model, two SIEM models               |
| Datadog Toto 2.0                 | forecast numeric series                                | `time-series-forecasting`                                   | six Toto 2.0 checkpoints                            |
| Spreadsheets                     | choose spreadsheet actions                             | `policy-learning`                                           | two Spreadsheet-RL checkpoints                      |
| ISO 20022, XBRL, FHIR            | read or tag standard messages and taxonomies           | `text-generation`, `text-classification`                    | three fine-tunes                                    |
| Schema matching                  | match columns or fields across schemas                 | `entity-resolution`                                         | two schema matchers                                 |
| Alert triage, RCA, runbooks      | classify, explain, draft                               | `text-classification`, `text-generation`                    | operations candidates on both pages                 |

## C. Observability: queries, dashboards, alerts and incidents

- **Writing queries.** PromQL fine-tunes: `AsyncBuilds/qwen3-1.7b-promql`, `lazos/qwen3-0.6b-promql`
  and `lazos/lfm2.5-350m-promql`; LogQL fine-tunes: `NiekWork/gemma-3-12b-logql-finetune`,
  `nl-to-logql/llama-3.1-logql` and `nl-to-logql/gemma-2-logql`. The tables are on the
  [query-language candidates page](../../capabilities/query-authoring/2026-12-28-query-language-candidates.md).
- **The vendor model.** `grafanalabs/o11y-1-flash` is a 27.78B vision-language model trained by
  Grafana Labs on 11,976 assistant turns from Grafana Assistant sessions; it builds dashboards,
  writes queries and investigates incidents with the Grafana MCP server. It is the one
  vendor-trained observability model found and spans three jobs (`query-authoring`,
  `text-generation` tools, and incident work); its GGUF and FP8 repositories are listed on the
  [query-language page](../../capabilities/query-authoring/2026-12-28-query-language-candidates.md).
- **The judge sibling.** Grafana Labs' `gavel-1-flash` (4.54B) and `gavel-1-nano` (2.21B) are
  text-classification judges for agent sessions (fail, partial, pass). They evaluate agents, not
  data-department work, and are named here only because they share the observability vendor.
- **Alerts and incidents.** Alert triage, on-call fault naming and log or data-quality labels
  are on the
  [operations classification page](../../capabilities/text-classification/2026-12-28-operations-candidates.md);
  root-cause explanations and runbooks are on the
  [operations generation page](../../capabilities/text-generation/2026-12-28-operations-and-standards-candidates.md).
  Log anomaly detection keeps its 2026-12-27 candidates under `anomaly-detection`.
- **Not found.** No open model was found for OpenTelemetry traces, writing a Prometheus alert
  rule from scratch (`o11y-alert-tuner-4b` proposes a patch to an existing rule), Grafana
  dashboard JSON as a standalone model, or LogQL beyond the small fine-tunes above.

## D. Infrastructure and pipeline configuration

Kubernetes, Ansible, Terraform, Airflow and dbt fine-tunes run from 0.13B to 35B parameters;
all are community models. They map to `code-completion`, whose effect now includes
configuration for a named tool. The rows are on the
[infrastructure and pipeline configuration page](../../capabilities/code-completion/2026-12-28-infrastructure-configuration-candidates.md).
Each candidate is a draft: the tool's own validator still decides whether a manifest,
playbook, module or DAG is valid.

No vendor open-weight model was found for these tools. The Grafana family is the only
vendor-trained family in this survey.

## E. Query authoring: SQL dialects and monitoring languages

`query-authoring` collects the SQL candidates of 2026-12-27 and adds:

- SQL dialects: `antgroup/Agentar-Scale-SQL-Generation-32B`,
  `CMBTech/CMB-Qwen3-8B-Flinksql` (Flink SQL), `rakshith2631/Qwen3_clickhouse_sql_coder` and
  `vishprometa/clickhouse-qwen3-1.7b-gguf`.
- Monitoring and logging languages: the PromQL and LogQL models above, plus the vendor model.
- The effect and boundary are stated once on the
  [query-authoring index](../../capabilities/query-authoring/README.md).

## F. Analytics, data science and data quality

- **Spreadsheet agents.** `Spreadsheet-RL/Spreadsheet-RL-4B` and `8B` are reinforcement-learning
  policies for spreadsheet tasks, under `policy-learning`
  ([page](../../capabilities/policy-learning/2026-12-28-spreadsheet-agent-candidates.md)).
- **Schema matching.** `LihSheng/qwen3.5-0.8b-schema-matching` and `qwen3-14b-schema-matching`
  match columns across schemas under `entity-resolution`
  ([page](../../capabilities/entity-resolution/2026-12-28-schema-matching-candidates.md)).
- **Data quality.** The fastText quality classifier and the data-quality judge are on the
  operations classification page; scoring rows of a table stays `tabular-prediction`.
- **Forecasting.** Datadog's Toto 2.0 family, 4m to 2.5B, is on the
  [Toto 2.0 page](../../capabilities/time-series-forecasting/2026-12-28-toto-2-candidates.md).
- **Table and chart output.** Table extraction stays `document-ocr` plus
  `visual-understanding`; no open model for chart or dashboard specification was found beyond
  the Grafana agent model.
- **Standard formats.** ISO 20022 and FHIR tool calls are on the
  [operations and standards page](../../capabilities/text-generation/2026-12-28-operations-and-standards-candidates.md);
  XBRL tagging is a closed-label classifier on the operations classification page.
  No FIX or SWIFT message model was found in this scan.

## G. Data-department verticals revisited

| Vertical                        | What this page adds                                                                                | Where             |
| ------------------------------- | -------------------------------------------------------------------------------------------------- | ----------------- |
| Information collection (V1)     | unchanged; web, OCR and speech candidates are on the 2026-12-27 page                               | 2026-12-27 survey |
| Development and production (V2) | query authoring, pipeline configuration, log and alert labels, incident explanation                | C, D, E           |
| Production operations           | alert triage, RCA, runbooks, observability queries and dashboards                                  | C                 |
| Analysis and modelling (V3)     | spreadsheet agents, schema matching, standard formats                                              | F                 |
| Data science (V4)               | data quality, schema matching, spreadsheet agents                                                  | F                 |
| Platform engineering (V5)       | query authoring and schema matching; lineage, catalogue and orchestration still have no open model | E, F              |
| Infrastructure (V6)             | Kubernetes, Terraform, Ansible, Kafka SRE, Toto 2.0                                                | B, C, D           |
| Cross-cutting functions         | agent workflows; Grafana's judge models are agent evaluation, not a department job                 | C                 |

Still without an open model: data lineage and catalog extraction beyond `entity-relation-extraction`
and `text-generation`; data profiling; orchestration engines; DolphinDB; OpenTelemetry traces;
chart or dashboard specifications; FIX and SWIFT messages.

## H. Licence red lines

| Category       | Licences                      | New candidates                                                                                                                                                                                                                                                        |
| -------------- | ----------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Commercial use | Apache-2.0, MIT, BSD-3-Clause | Grafana o11y-1-flash, the Apache-licensed Kubernetes, Terraform, Airflow and dbt models, Toto 2.0, Spreadsheet-RL, Agentar, CMB Flink SQL, schema matchers, ISO 20022, XBRL, FHIR, root-cause analyzers, o11y-alert-tuner, on-call classifier, Kafka SRE, SIEM models |
| Conditional    | llama3, gemma, other          | nl-to-logql llama-3.1-logql (Llama 3), gemma-2-logql (Gemma), lfm2.5-350m-promql, taguser ansible, lanczos dbt LoRA                                                                                                                                                   |
| Non-commercial | none new                      | —                                                                                                                                                                                                                                                                     |
| Undeclared     | no licence field              | granite-ansible, qwen2.5-1.5b-airflow, airflow LoRA, starcoder2 dbt, clickhouse 1.7b, Dumi2025 log anomaly, llama-3.2-3b-sys-log-analysis, gemma-RCA, incident-commander, smollm2-noc-runbooks                                                                        |
| Read the card  | `other`                       | lfm2.5-350m-promql, taguser ansible, lanczos dbt LoRA                                                                                                                                                                                                                 |

External deliverables use only the commercial-use row. The conditional row needs the full text
read and its conditions met. Non-commercial and undeclared models stay in internal research
until replaced.

## I. Memory tiers

All new candidates fit at most 32 GB at Q4. At BF16, `Agentar-Scale-SQL-Generation-32B` (about
72 GB) sits in the 64 to 96 GB tier, and `o11y-1-flash` (about 61 GB) plus the three 14.77B
models (`ansible-galaxy`, `ISO20022`, schema-matching) cross into 32 to 64 GB. At Q8,
`o11y-1-flash` (about 31 GB) and the three 14.77B models (about 16 GB) fit at most 32 GB.

## J. Excluded and unproved

- Not measured: every memory figure is an estimate from the parameter count; no RTX 6000 Pro
  run exists; no candidate was tested on the department's own data, alerts, schemas or tools.
- Not verified: the licences of the undeclared community checkpoints; whether the long-tail
  fine-tunes are trained on current tool versions; whether they pass the tools' own validators.
- Not covered: hosted or closed observability models; FIX and SWIFT; OpenTelemetry traces;
  orchestration and lineage products; models the search did not return.
- Excluded from this page: media generation, speech and OCR, already covered on the 2026-12-27
  and 2026-12-26 pages.

## Related pages

- [2026-12-27 data-department survey](2026-12-27-data-department-model-survey.md)
- [Query authoring](../../capabilities/query-authoring/README.md)
- [Infrastructure and pipeline configuration](../../capabilities/code-completion/2026-12-28-infrastructure-configuration-candidates.md)
- [Operations classification](../../capabilities/text-classification/2026-12-28-operations-candidates.md)
- [Operations and standards generation](../../capabilities/text-generation/2026-12-28-operations-and-standards-candidates.md)
- [Schema matching](../../capabilities/entity-resolution/2026-12-28-schema-matching-candidates.md)
- [Spreadsheet agents](../../capabilities/policy-learning/2026-12-28-spreadsheet-agent-candidates.md)
- [Toto 2.0](../../capabilities/time-series-forecasting/2026-12-28-toto-2-candidates.md)
- [Survey method](../../../governance/surveys.md)
