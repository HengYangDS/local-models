---
subject: local-models:research:data-department:survey
role: research
state: canonical
relations:
  informs:
    - ../../../reference/capabilities/README.md
    - ../quant-finance/survey.md
---

# Data-department models for one RTX 6000 Pro

This page maps the open-weight models and libraries a data department uses on one RTX 6000 Pro
card with 96 GB of VRAM to the capabilities that name their effects. Its scope follows the
department's own documents: the charter, organisation model, production-quality guide and data
map in the department's private recruitment repository, and the document index of
`data-department-work-guidelines`. It covers information collection, development and
production, production operations, analysis and modelling, data science, platform engineering,
infrastructure, the three cross-cutting functions (paradigm research, product governance and
operations delivery), and the standard components the department configures (Grafana,
Prometheus, Loki, Kubernetes, Ansible, Terraform, Airflow, dbt, Kafka, SIEM).

Every job maps to the capability that names its effect, and the candidate tables sit under
`docs/research/capabilities/<capability>/candidates.md`. Orchestration, storage, catalog,
lineage, quality-check and database products are tools a model sits beside, not capabilities.
No new host run was made for this page: parameter counts and licences are API metadata, and
every memory figure is an estimate from the parameter count.

## Scope and method

- **Target.** One RTX 6000 Pro (96 GB, Blackwell) with three weight tiers: at most 32 GB, 32 to
  64 GB, and 64 to 96 GB. This Mac's unified memory is not discussed. Tier arithmetic is in the
  [survey method](../../../governance/surveys.md#memory-tiers); the
  [quant-finance survey](../quant-finance/survey.md#m-memory-tiers-and-resident-sets) holds its
  workload sets.
- **Inclusion.** Open-weight models and open-source libraries for the department's jobs,
  including the tools and languages it configures. Closed models and hosted APIs are left out.
  `computer-use` is in scope: the information-collection seat names automation of websites,
  mobile apps and mini-programs, and the catalog lists the capability as `untested`.
- **Sources.** Parameter counts, licences, creation dates and download counts come from the
  Hugging Face API; library licences, stars and last push come from the GitHub API. The
  candidate pages name the read dates (2026-12-25 to 2026-12-28); the shared method is the
  [survey method](../../../governance/surveys.md).
- **Limits.** A model the searches did not return is not covered. Publisher benchmark results
  are not host evidence.

## Department map

| Department function             | Work                                                                                              | Capability or tool                                                                                                                                         | Section |
| ------------------------------- | ------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | ------- |
| Information collection (V1)     | websites, mobile apps, mini-programs, open APIs, interactive pages, file drops                    | `web-extraction`, `computer-use`, `document-ocr`                                                                                                           | B1      |
| Information collection (V1)     | speech, audio and multilingual material                                                           | `speech-recognition`, `audio-understanding`, `speech-synthesis`, `translation`                                                                             | B2      |
| Information collection (V1)     | change detection, deduplication, similarity                                                       | `text-embedding`, `multimodal-embedding`, `reranking`, `anomaly-detection`                                                                                 | B3      |
| Development and production (V2) | SQL and batch queries over warehouse and lakehouse schemas                                        | `query-authoring`                                                                                                                                          | C1      |
| Development and production (V2) | pipeline, SQL and backfill code                                                                   | `code-completion`, `code-retrieval`                                                                                                                        | C2      |
| Development and production (V2) | data quality checks, reconciliation, PIT checks                                                   | `text-generation`, `tabular-prediction`, `anomaly-detection`                                                                                               | C3      |
| Development and production (V2) | releases, run calendar, monitoring, incident review, runbooks                                     | `anomaly-detection`, `time-series-forecasting`, `text-classification`, `text-generation`, `text-embedding`, `reranking`                                    | D       |
| Analysis and modelling (V3)     | filings, announcements, fundamental and industry data                                             | `document-ocr`, `entity-relation-extraction`, `text-generation`, `visual-understanding`                                                                    | E1      |
| Analysis and modelling (V3)     | price, volume, quantitative objects, indicators, lead-lag                                         | `time-series-forecasting`, `tabular-prediction`, `symbolic-regression`, `causal-inference`                                                                 | E2      |
| Data science (V4)               | alternative-data value, coverage, profiling, sample and feature construction, leakage control     | `text-embedding`, `multimodal-embedding`, `text-classification`, `document-ocr`, `speech-recognition`, `tabular-prediction`, `entity-resolution`           | F       |
| Platform engineering (V5)       | ingestion connectors, data contracts, semantic layer, lineage, catalogue, data map, access, audit | `query-authoring`, `entity-relation-extraction`, `entity-resolution`, `text-embedding`, `reranking`, `code-retrieval`, `pii-redaction`, `safety-filtering` | G       |
| Infrastructure (V6)             | logs, capacity, incidents, automation code, storage and queues                                    | `anomaly-detection`, `time-series-forecasting`, `text-generation`, `code-completion`                                                                       | H       |
| Cross-cutting functions         | paradigm research, product governance, operations delivery                                        | `text-generation`, `computer-use`, `text-embedding`, `reranking`, `entity-resolution`, `time-series-forecasting`                                           | I       |

## A. Capabilities

- `query-authoring` (omitted) covers writing a query in a query language from a question over a
  schema or catalogue: SQL dialects, PromQL and LogQL. It was named `text-to-sql` before
  2026-12-28.
- `entity-resolution` (omitted) matches records and schema columns across sources;
  `web-extraction` (omitted) turns a web page into clean text or records.
- `code-completion` (omitted) covers writing or completing code or configuration for a named
  tool, including Kubernetes, Ansible, Terraform, Airflow and dbt.
- Alert, incident, log and data-quality labels belong to `text-classification`; root-cause
  explanations, Sigma rules and standard-format messages belong to `text-generation`; schema
  matching belongs to `entity-resolution`; spreadsheet agents belong to `policy-learning`;
  Toto 2.0 belongs to `time-series-forecasting`; log anomaly detection is the log-text case of
  `anomaly-detection`.
- The catalog lists 42 capabilities; a capability is the effect for the caller, not a tool.

## B. Information collection (V1)

The seat names websites, mobile apps, mini-programs, open APIs, interactive pages and file
drops; access automation, parsing, change detection, access-limit handling, collection
stability, external-resource acceptance and compliance boundaries.

### B1. Web, app and file collection

- Web pages and APIs: `web-extraction` (A3); a page that only renders in a browser goes to
  `computer-use` (untested; one first action of `fara-1-5-4b` and the 2026-12-18 candidate list
  are on the [2026-12-18 survey](../../workstation/local-model-survey-at-96gb.md)).
- Files and scanned documents: `document-ocr` (chosen); candidates on
  [its page](../../capabilities/document-ocr/candidates.md).

### B2. Spoken and multilingual material

`speech-recognition` (chosen; [candidates](../../capabilities/speech-recognition/candidates.md)),
`audio-understanding` (chosen; [candidates](../../capabilities/audio-understanding/candidates.md)),
`speech-synthesis` (chosen; [candidates](../../capabilities/speech-synthesis/candidates.md))
and `translation` (omitted; [candidates](../../capabilities/translation/candidates.md)).
The streaming speech model is the separate `streaming-speech-recognition` capability (untested).

### B3. Change detection, deduplication and similarity

`text-embedding` (chosen; [candidates](../../capabilities/text-embedding/candidates.md)),
`multimodal-embedding` (chosen; [candidates](../../capabilities/multimodal-embedding/candidates.md)),
`reranking` (chosen; [candidates](../../capabilities/reranking/candidates.md)) and
`anomaly-detection` (omitted; [numeric candidates](../../capabilities/anomaly-detection/candidates.md)).
A page that changed is found by comparing embeddings or extracted records; whether the change
is unusual is the `anomaly-detection` flag.

## C. Development and production (V2)

The seats cover batch and medium-high-frequency jobs, SQL, backfills and point-in-time (PIT)
data, and production quality and operations (data quality checks, release evidence,
reconciliation, monitoring, incident review, run calendar and runbooks).

### C1. Queries and SQL

`query-authoring` (A1).

### C2. Pipeline, SQL and backfill code

`code-completion` (omitted; [candidates](../../capabilities/code-completion/candidates.md)).
Code retrieval is the separate `code-retrieval` (chosen;
[candidates](../../capabilities/code-retrieval/candidates.md)).

### C3. Data quality checks and reconciliation

- The checks, the threshold comparison, the reconciliation arithmetic and the consumable-state
  flag are deterministic: no model is needed and none should set them.
- A model drafts a check rule or explains a failed check from the table schema and the failure
  text: `text-generation` (chosen;
  [candidates](../../capabilities/text-generation/candidates.md)).
- Value anomalies and distribution drift: `anomaly-detection` (omitted;
  [candidates](../../capabilities/anomaly-detection/candidates.md)), including the
  [log libraries and models](../../capabilities/anomaly-detection/candidates.md#log-parsing-and-log-anomaly-libraries).
- Row scoring and reconciliation flags: `tabular-prediction` (omitted;
  [candidates](../../capabilities/tabular-prediction/candidates.md)).

### C4. Releases, calendar, monitoring and incidents

Covered by section D.

## D. Production operations

The production-quality guide separates the data-quality-check state from the consumable state
and defines release states: do not release, canary, limited, official, rollback and retired. It
runs a cadence: before release, while running, after release, before the open, and after the
close. None of those states is set by a model. A model can draft, classify, explain, triage or
detect; the state, the gate and the release evidence stay with the department's checks.

| Moment          | Deterministic part                                       | Model-assisted job                                                     | Capability                                                            |
| --------------- | -------------------------------------------------------- | ---------------------------------------------------------------------- | --------------------------------------------------------------------- |
| Before release  | checks run, evidence recorded, release state decided     | draft a check rule; read a failed check; OCR a vendor file             | `text-generation`, `document-ocr`                                     |
| While running   | schedules and jobs run; assertions and alerts fire       | flag abnormal values, logs and drift; forecast capacity; triage alerts | `anomaly-detection`, `time-series-forecasting`, `text-classification` |
| After release   | reconciliation and counts are computed                   | explain a break or a failed reconciliation; draft the review           | `text-generation`                                                     |
| Before the open | calendars and completeness checks compare dates and keys | flag a departure from the usual pattern                                | `anomaly-detection`                                                   |
| After the close | counts and timestamps are compared with the calendar     | summarise the day's failures and checks                                | `text-generation`                                                     |

Runbooks and past incident reviews are retrieved for an on-call question with
`text-embedding`, `reranking` and `code-retrieval`; alert text is classified with
`text-classification` (chosen;
[candidates](../../capabilities/text-classification/candidates.md)). The next item
after an incident is a review record; a model may draft it from the evidence but the evidence
and the verdict stay the department's.

### D1. Log anomaly detection and log parsing

Capability `anomaly-detection` (omitted): its log libraries and two small models — `loglizer`,
`Drain3`, `logparser`, `logbert`, `bert-log-anomaly-detection` and `log-analysis-slm-3b-GGUF` —
are on
[the log candidates page](../../capabilities/anomaly-detection/candidates.md).
`Drain3` parses templates without a model; the learned part is anomaly detection over parsed
or raw logs.

### D2. Capacity and volume

`time-series-forecasting` (omitted;
[candidates](../../capabilities/time-series-forecasting/candidates.md)).

## E. Analysis and modelling (V3)

The seats cover market and price-volume analysis, fundamentals and industry, quantitative
object models and indicator systems, and PIT and lead-lag data.

### E1. Filings, announcements and fundamental data

`document-ocr` for scanned pages; `entity-relation-extraction` (omitted;
[candidates](../../capabilities/entity-relation-extraction/candidates.md)) for
entities and relations in text; `text-generation` and `visual-understanding` (chosen;
[candidates](../../capabilities/visual-understanding/candidates.md)) for reading and
summarising; `entity-resolution` (A2) for matching companies and securities across sources.

### E2. Price, volume and quantitative objects

`time-series-forecasting`, `tabular-prediction`, `symbolic-regression` and `causal-inference`
(all omitted; candidates on their pages:
[time series](../../capabilities/time-series-forecasting/candidates.md),
[tabular](../../capabilities/tabular-prediction/candidates.md),
[symbolic regression](../../capabilities/symbolic-regression/candidates.md),
[causal inference](../../capabilities/causal-inference/candidates.md)). Policy
learning and decision tools are on the quant-finance survey, section G.

## F. Data science (V4)

The seats cover alternative-data value discovery, coverage of standardised data products,
data profiling, sample construction, large-scale feature building and extraction with Ray and
Python parallelism and Arrow, PIT and look-ahead bias, isolation, engineering re-validation and
controlled downstream use.

- Alternative data and profiling: `text-classification`, `text-embedding`,
  `multimodal-embedding`, `audio-understanding`, `speech-recognition`, `document-ocr` and
  `visual-understanding`, linked above.
- Samples and features: `tabular-prediction`, `time-series-forecasting`, `entity-resolution`
  and `text-generation` (feature and extraction code); `code-retrieval` for existing code.
- Isolation and re-validation: the checks are the department's; a model is not part of the
  leakage boundary.

## G. Platform engineering (V5)

The seats cover ingestion and connectors, data contracts, batch and stream landing,
partitioning and backfill workflows, DolphinDB and time-series warehousing, lakehouse, the
semantic layer, multi-source comparison and fusion, data quality checks, quality, lineage,
data map, catalogue, access, audit, sample building, feature management, evaluation records and
replay, internal tools, agent access and workflow orchestration.

- **Ingestion and contracts:** `web-extraction`, `document-ocr`, `query-authoring` and
  `code-completion` for connector and transform code.
- **Catalogue, lineage, semantic layer and entity mapping:** `entity-relation-extraction` to
  pull tables, columns and relations from DDL and documents; `entity-resolution` to map
  columns, keys and entities across sources and to resolve conflicts; `text-embedding` and
  `reranking` for catalogue and lineage search; `code-retrieval` for transform code;
  `text-generation` for contract and description drafts.
- **Access, audit and personal data:** `pii-redaction` (omitted) and `safety-filtering`
  (omitted); candidates on their pages.
- **Evaluation records, replay and agent access:** `text-generation` with tool calling;
  `computer-use` where an interface has no API.

### G1. Tools, not capabilities

Workflow orchestration (Temporal, Airflow, Dagster, DolphinScheduler, Prefect, Argo), message
and cache systems (Kafka, Redis, MongoDB), the time-series warehouse (DolphinDB), lakehouse
and relational stores, and the data-quality, lineage and catalogue products are deterministic
tools or platforms. They carry no model capability and are not candidate tables here.

## H. Infrastructure (V6)

The seats cover AI compute, public and private cloud, code hosting and automated build, CI/CD,
artefact distribution, containers and Kubernetes and Argo, resource queues, network and data
return, object, file, block and distributed storage, lakehouse storage, relational database
engines, capacity, reliability, cost, monitoring, backup and recovery.

- Logs, monitoring and fault analysis: `anomaly-detection` (D1); a general model with RAG over
  runbooks and past incidents: `text-generation`.
- Capacity and cost: `time-series-forecasting`.
- Automation code: `code-completion`; retrieval: `code-retrieval`.
- Backups, queues, storage and containers are not model jobs.

## I. Cross-cutting functions

- **Paradigm research** (agent ways of working and process engineering; data technology stack
  research): `text-generation` with tool calling, `computer-use` and knowledge retrieval with
  `text-embedding` and `reranking`.
- **Product governance** (data service governance; data asset governance): `entity-resolution`,
  `entity-relation-extraction`, `text-embedding`, `reranking` and `text-generation` for
  contracts, lineage, catalogue and the data map.
- **Operations delivery** (budget, external resources, schedule, dependencies, risk and
  cross-project trade-offs): `text-generation` for summaries and drafts;
  `time-series-forecasting` for volume and cost projections.

## J. Standard components and operations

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

### Observability

- **Writing queries.** PromQL fine-tunes: `AsyncBuilds/qwen3-1.7b-promql`, `lazos/qwen3-0.6b-promql`
  and `lazos/lfm2.5-350m-promql`; LogQL fine-tunes: `NiekWork/gemma-3-12b-logql-finetune`,
  `nl-to-logql/llama-3.1-logql` and `nl-to-logql/gemma-2-logql`. The tables are on the
  [query-language candidates page](../../capabilities/query-authoring/candidates.md).
- **The vendor model.** `grafanalabs/o11y-1-flash` is a 27.78B vision-language model trained by
  Grafana Labs on 11,976 assistant turns from Grafana Assistant sessions; it builds dashboards,
  writes queries and investigates incidents with the Grafana MCP server. It is the one
  vendor-trained observability model found and spans three jobs (`query-authoring`,
  `text-generation` tools, and incident work); its GGUF and FP8 repositories are listed on the
  [query-language page](../../capabilities/query-authoring/candidates.md).
- **The judge sibling.** Grafana Labs' `gavel-1-flash` (4.54B) and `gavel-1-nano` (2.21B) are
  text-classification judges for agent sessions (fail, partial, pass). They evaluate agents, not
  data-department work, and are named here only because they share the observability vendor.
- **Alerts and incidents.** Alert triage, on-call fault naming and log or data-quality labels
  are on the
  [operations classification page](../../capabilities/text-classification/candidates.md);
  root-cause explanations and runbooks are on the
  [operations generation page](../../capabilities/text-generation/candidates.md).
  Log anomaly detection candidates are under `anomaly-detection`.
- **Not found.** No open model was found for OpenTelemetry traces, writing a Prometheus alert
  rule from scratch (`o11y-alert-tuner-4b` proposes a patch to an existing rule), Grafana
  dashboard JSON as a standalone model, or LogQL beyond the small fine-tunes above.

### Infrastructure and pipeline configuration

Kubernetes, Ansible, Terraform, Airflow and dbt fine-tunes run from 0.13B to 35B parameters;
all are community models. They map to `code-completion`, whose effect now includes
configuration for a named tool. The rows are on the
[code-completion candidates page](../../capabilities/code-completion/candidates.md).
Each candidate is a draft: the tool's own validator still decides whether a manifest,
playbook, module or DAG is valid.

No vendor open-weight model was found for these tools. The Grafana family is the only
vendor-trained family in this survey.

### Query authoring

`query-authoring` covers the SQL candidates above and the monitoring and dialect candidates:

- SQL dialects: `antgroup/Agentar-Scale-SQL-Generation-32B`,
  `CMBTech/CMB-Qwen3-8B-Flinksql` (Flink SQL), `rakshith2631/Qwen3_clickhouse_sql_coder` and
  `vishprometa/clickhouse-qwen3-1.7b-gguf`.
- Monitoring and logging languages: the PromQL and LogQL models above, plus the vendor model.
- The effect and boundary are stated once on the
  [query-authoring index](../../capabilities/query-authoring/README.md).

### Analytics and standards

- **Spreadsheet agents.** `Spreadsheet-RL/Spreadsheet-RL-4B` and `8B` are reinforcement-learning
  policies for spreadsheet tasks, under `policy-learning`
  ([page](../../capabilities/policy-learning/candidates.md)).
- **Schema matching.** `LihSheng/qwen3.5-0.8b-schema-matching` and `qwen3-14b-schema-matching`
  match columns across schemas under `entity-resolution`
  ([page](../../capabilities/entity-resolution/candidates.md)).
- **Data quality.** The fastText quality classifier and the data-quality judge are on the
  text-classification candidates page; scoring rows of a table stays `tabular-prediction`.
- **Forecasting.** Datadog's Toto 2.0 family, 4m to 2.5B, is on the
  [Toto 2.0 page](../../capabilities/time-series-forecasting/candidates.md).
- **Table and chart output.** Table extraction stays `document-ocr` plus
  `visual-understanding`; no open model for chart or dashboard specification was found beyond
  the Grafana agent model.
- **Standard formats.** ISO 20022 and FHIR tool calls are on the
  [operations and standards page](../../capabilities/text-generation/candidates.md);
  XBRL tagging is a closed-label classifier on the operations classification page.
  No FIX or SWIFT message model was found in this scan.

## K. Licence red lines

| Category       | Licences                                          | Candidates                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| -------------- | ------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Commercial use | Apache-2.0, MIT, BSD-3-Clause, OpenMDW, CC-BY-4.0 | Grafana o11y-1-flash, the Apache-licensed Kubernetes, Terraform, Airflow and dbt models, Toto 2.0, Spreadsheet-RL, Agentar, CMB Flink SQL, schema matchers, ISO 20022, FHIR, root-cause analyzers, o11y-alert-tuner, on-call classifier, Kafka SRE, SIEM models, OmniSQL, Arctic-Text2SQL-R1, SQLForge, SQLinguist, Align-SQL, flash-sqlite, Minnow-SQL, SLMAgents, Qwen3-Coder, NuExtract3, splink, dedupe, recordlinkage, loglizer, Drain3, logbert, bert-log-anomaly-detection, arctic-embed-xs-entity-resolution |
| Conditional    | CC-BY-SA-4.0, llama3, gemma                       | sqlcoder-7b-2, nl-to-logql llama-3.1-logql (Llama 3), gemma-2-logql (Gemma)                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| Non-commercial | CC-BY-NC-4.0                                      | ReaderLM-v2                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| Undeclared     | no licence field; all rights reserved             | SiriusAI-Text2SQL-9b and 27b, granite-ansible, qwen2.5-1.5b-airflow, airflow LoRA, starcoder2 dbt, clickhouse 1.7b, Dumi2025 log anomaly, llama-3.2-3b-sys-log-analysis, gemma-RCA, incident-commander, smollm2-noc-runbooks                                                                                                                                                                                                                                                                                         |
| Read the card  | `other`; NOASSERTION with a per-parser file       | lfm2.5-350m-promql, taguser ansible, lanczos dbt LoRA, log-analysis-slm-3b-GGUF, logparser (each parser its own licence), loghub (dataset)                                                                                                                                                                                                                                                                                                                                                                           |

External deliverables use only the commercial-use row. The conditional row needs the full text
read and its conditions met. Non-commercial and undeclared models stay in internal research
until replaced.

## L. Memory tiers and resident sets

For the SQL query authoring candidates: at Q4 every candidate fits at most 32 GB except
`Qwen3-Coder-Next` (about 48 GB, 32 to 64 GB). At Q8, `OmniSQL-14B` and
`SiriusAI-Text2SQL-27b` fit at most 32 GB, and `Qwen3-Coder-30B-A3B-Instruct` (about 34 GB)
sits in 32 to 64 GB. At BF16, `OmniSQL-14B` (about 33 GB), `SiriusAI-Text2SQL-27b` (about
60 GB) and `Qwen3-Coder-30B-A3B-Instruct` (about 67 GB) move up a tier, and `OmniSQL-32B`
(about 72 GB) reaches 64 to 96 GB.

All new candidates fit at most 32 GB at Q4. At BF16, `Agentar-Scale-SQL-Generation-32B` (about
72 GB) sits in the 64 to 96 GB tier, and `o11y-1-flash` (about 61 GB) plus the three 14.77B
models (`ansible-galaxy`, `ISO20022`, schema-matching) cross into 32 to 64 GB. At Q8,
`o11y-1-flash` (about 31 GB) and the three 14.77B models (about 16 GB) fit at most 32 GB.

Three workload sets for the department:

- **Data production day:** one `web-extraction` or `document-ocr` model, one `text-classification`
  model, a `text-embedding` model and a 7B `query-authoring` model at Q4; all fit together in 32 GB.
- **Production operations:** the log library or classifier, embedding and reranking, and one
  general model for incident questions; a general model at Q4 27 to 35B fits in 32 GB.
- **Analysis:** one general model, `document-ocr`, `entity-relation-extraction` and a tabular
  or time-series model take turns, switched per task.

## M. Excluded and unproved

- Read for the scope: the charter, organisation model, production-quality guide and data map of
  the department's private recruitment repository, and the document index of
  `data-department-work-guidelines`.
  Other documents and the candidate-dev and worktree copies were not read.
- Not verified: the licences of the two undeclared SiriusAI checkpoints; the per-parser
  licences of `logpai/logparser`; the licence of `logpai/loghub`; the `other` licence of
  `log-analysis-slm-3b-GGUF`. `LogIntelligence/LogParser` did not resolve on the GitHub API on
  2026-12-27 and is not listed.
- Excluded: closed models and hosted APIs; this Mac's unified memory; large-scale pretraining;
  the media generation kinds (image, video, music, 3D).
- Not covered: a model the searches did not return; publisher benchmark results are not
  quoted here as host evidence.
- Not measured: every memory figure is an estimate from the parameter count; no RTX 6000 Pro
  run exists; no candidate was tested on the department's own data, alerts, schemas or tools.
- Not verified: the licences of the undeclared community checkpoints; whether the long-tail
  fine-tunes are trained on current tool versions; whether they pass the tools' own validators.
- Not covered: hosted or closed observability models; FIX and SWIFT; OpenTelemetry traces;
  orchestration and lineage products; models the search did not return.
- Excluded from this page: media generation (image, video, music, 3D); speech and OCR are in
  sections B1 and B2.
- Still without an open model: data profiling, DolphinDB, chart or dashboard specifications,
  FIX and SWIFT messages, and OpenTelemetry traces.

## Related pages

- [Quant-finance models for one RTX 6000 Pro](../quant-finance/survey.md)
- [Local model survey at 96 GB (2026-12-18)](../../workstation/local-model-survey-at-96gb.md)
- [Survey method](../../../governance/surveys.md)
- Capability references: [document-ocr](../../../reference/capabilities/document-ocr.md),
  [speech-recognition](../../../reference/capabilities/speech-recognition.md),
  [text-embedding](../../../reference/capabilities/text-embedding.md),
  [reranking](../../../reference/capabilities/reranking.md),
  [text-classification](../../../reference/capabilities/text-classification.md),
  [text-generation](../../../reference/capabilities/text-generation.md),
  [visual-understanding](../../../reference/capabilities/visual-understanding.md),
  [code-retrieval](../../../reference/capabilities/code-retrieval.md)
