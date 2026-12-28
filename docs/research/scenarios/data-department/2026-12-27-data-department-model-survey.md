---
subject: local-models:research:data-department:2026-12-27-data-department-model-survey
role: research
state: canonical
relations:
  informs:
    - ../../../reference/capabilities/README.md
    - ../quant-finance/2026-12-26-quant-finance-model-survey.md
---

# Data-department models for one RTX 6000 Pro (2026-12-27)

This page surveys the open-weight model kinds a data department uses on one RTX 6000 Pro card
with 96 GB of VRAM. It sits beside the
[2026-12-26 quant-finance survey](../quant-finance/2026-12-26-quant-finance-model-survey.md):
the research, trading and compliance capabilities the two share keep their candidate pages
there, and the sections below link to them. The scope follows the department's own documents,
read on 2026-12-27: the charter, organisation model, production-quality guide and data map in
`data-department-recruitment`, and the document index of `data-department-work-guidelines`.
Those documents describe a wider scope than the quant-finance survey covered: information
collection, development and production, production operations, platform engineering,
infrastructure and the three cross-cutting functions (paradigm research, product governance
and operations delivery). The owner named production operations as a missing scenario.

Every job is mapped to the capability that names its effect. Capabilities the 2026-12-26
survey already listed keep their candidate tables under `docs/research/<capability>/` and are
linked here. Three jobs had no capability until this page; they are now `omitted` entries in
`catalog/capabilities.toml`: text-to-SQL, entity resolution and web extraction. Log anomaly
detection and log parsing are the log-text case of the existing `anomaly-detection` capability
and have a dated candidate page there. Orchestration, storage, catalog, lineage, quality-check
and database products are tools a model sits beside, not capabilities; the map says so.

The capability named `text-to-sql` when this page was written is now `query-authoring`; see
[the 2026-12-28 survey](2026-12-28-platform-and-operations-model-survey.md). No new host run was
made for this page: every parameter count and licence is API metadata, and
every memory figure is an estimate from the parameter count.

## Scope and method

- **Target.** One RTX 6000 Pro (96 GB, Blackwell) with three weight tiers: at most 32 GB, 32 to
  64 GB, and 64 to 96 GB. This Mac's unified memory is not discussed. The tier arithmetic and
  the three workload sets are on the
  [2026-12-26 survey, section M](../quant-finance/2026-12-26-quant-finance-model-survey.md#m-memory-tiers-and-resident-sets).
- **Inclusion.** Open-weight models and open-source libraries for the department's jobs.
  Closed models and hosted APIs are left out. Unlike the 2026-12-26 survey, `computer-use` is
  in scope: the information-collection seat names automation of websites, mobile apps and
  mini-programs, and the catalog lists the capability as `untested`.
- **Sources.** Parameter counts, licences, creation dates and download counts come from the
  Hugging Face API read on 2026-12-27. Library licences, stars and last push come from the
  GitHub API on 2026-12-27. `undeclared` means the card has no licence field, so all rights
  stay with the author; `other` is a custom licence the card must be read for.
- **Tier positions.** Estimated from the parameter count: BF16 about 2.2 GB per 1B parameters
  with 10 % overhead, FP8 or Q8 about 1.1, Q4 about 0.6. These are weights only; KV cache,
  activations and framework overhead come on top. Nothing was measured on an RTX 6000 Pro.
- **Limits.** A model the searches did not return is not covered. Published benchmark results
  are not quoted as host evidence.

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

## A. New capabilities

### A1. SQL query authoring

Capability `query-authoring` (omitted): its fifteen candidates, including two general code models
for comparison, are on
[the capability's candidates page](../../capabilities/query-authoring/2026-12-27-data-department-candidates.md).
The department's platform, analysis and development seats all query warehouse, lakehouse and
time-series databases; this capability names writing the query, not running it.

### A2. Entity resolution

Capability `entity-resolution` (omitted): its three libraries and one small embedding model
are on
[the capability's candidates page](../../capabilities/entity-resolution/2026-12-27-data-department-candidates.md).
It covers matching the same entity across sources — security identifiers across vendors,
instruments across exchanges, and columns or keys across two schemas. It is distinct from
`entity-relation-extraction`, which pulls entities and relations out of text.

### A3. Web extraction

Capability `web-extraction` (omitted): its four candidates are on
[the capability's candidates page](../../capabilities/web-extraction/2026-12-27-data-department-candidates.md).
It turns an HTML page into clean text or records that follow a supplied JSON template.

## B. Information collection (V1)

The seat names websites, mobile apps, mini-programs, open APIs, interactive pages and file
drops; access automation, parsing, change detection, access-limit handling, collection
stability, external-resource acceptance and compliance boundaries.

### B1. Web, app and file collection

- Web pages and APIs: `web-extraction` (A3); a page that only renders in a browser goes to
  `computer-use` (untested; one first action of `fara-1-5-4b` and the 2026-12-18 candidate list
  are on the [2026-12-18 survey](../../workstation/2026-12-18-local-model-survey-at-96gb.md)).
- Files and scanned documents: `document-ocr` (chosen); candidates on
  [its page](../../capabilities/document-ocr/2026-12-26-quant-finance-candidates.md).

### B2. Spoken and multilingual material

`speech-recognition` (chosen; [candidates](../../capabilities/speech-recognition/2026-12-26-quant-finance-candidates.md)),
`audio-understanding` (chosen; [candidates](../../capabilities/audio-understanding/2026-12-26-quant-finance-candidates.md)),
`speech-synthesis` (chosen; [candidates](../../capabilities/speech-synthesis/2026-12-26-quant-finance-candidates.md))
and `translation` (omitted; [candidates](../../capabilities/translation/2026-12-26-quant-finance-candidates.md)).
The streaming speech model is the separate `streaming-speech-recognition` capability (untested).

### B3. Change detection, deduplication and similarity

`text-embedding` (chosen; [candidates](../../capabilities/text-embedding/2026-12-26-quant-finance-candidates.md)),
`multimodal-embedding` (chosen; [candidates](../../capabilities/multimodal-embedding/2026-12-26-quant-finance-candidates.md)),
`reranking` (chosen; [candidates](../../capabilities/reranking/2026-12-26-quant-finance-candidates.md)) and
`anomaly-detection` (omitted; [numeric candidates](../../capabilities/anomaly-detection/2026-12-26-quant-finance-candidates.md)).
A page that changed is found by comparing embeddings or extracted records; whether the change
is unusual is the `anomaly-detection` flag.

## C. Development and production (V2)

The seats cover batch and medium-high-frequency jobs, SQL, backfills and point-in-time (PIT)
data, and production quality and operations (data quality checks, release evidence,
reconciliation, monitoring, incident review, run calendar and runbooks).

### C1. Queries and SQL

`query-authoring` (A1).

### C2. Pipeline, SQL and backfill code

`code-completion` (omitted; [candidates](../../capabilities/code-completion/2026-12-26-quant-finance-candidates.md)).
Code retrieval is the separate `code-retrieval` (chosen;
[candidates](../../capabilities/code-retrieval/2026-12-26-quant-finance-candidates.md)).

### C3. Data quality checks and reconciliation

- The checks, the threshold comparison, the reconciliation arithmetic and the consumable-state
  flag are deterministic: no model is needed and none should set them.
- A model drafts a check rule or explains a failed check from the table schema and the failure
  text: `text-generation` (chosen;
  [candidates](../../capabilities/text-generation/2026-12-26-quant-finance-candidates.md)).
- Value anomalies and distribution drift: `anomaly-detection` (omitted;
  [candidates](../../capabilities/anomaly-detection/2026-12-26-quant-finance-candidates.md)) and its
  [log candidates](../../capabilities/anomaly-detection/2026-12-27-data-department-candidates.md) on the
  anomaly-detection page.
- Row scoring and reconciliation flags: `tabular-prediction` (omitted;
  [candidates](../../capabilities/tabular-prediction/2026-12-26-quant-finance-candidates.md)).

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
[candidates](../../capabilities/text-classification/2026-12-26-quant-finance-candidates.md)). The next item
after an incident is a review record; a model may draft it from the evidence but the evidence
and the verdict stay the department's.

### D1. Log anomaly detection and log parsing

Capability `anomaly-detection` (omitted): its log libraries and two small models — `loglizer`,
`Drain3`, `logparser`, `logbert`, `bert-log-anomaly-detection` and `log-analysis-slm-3b-GGUF` —
are on
[the log candidates page](../../capabilities/anomaly-detection/2026-12-27-data-department-candidates.md).
`Drain3` parses templates without a model; the learned part is anomaly detection over parsed
or raw logs.

### D2. Capacity and volume

`time-series-forecasting` (omitted;
[candidates](../../capabilities/time-series-forecasting/2026-12-26-quant-finance-candidates.md)).

## E. Analysis and modelling (V3)

The seats cover market and price-volume analysis, fundamentals and industry, quantitative
object models and indicator systems, and PIT and lead-lag data.

### E1. Filings, announcements and fundamental data

`document-ocr` for scanned pages; `entity-relation-extraction` (omitted;
[candidates](../../capabilities/entity-relation-extraction/2026-12-26-quant-finance-candidates.md)) for
entities and relations in text; `text-generation` and `visual-understanding` (chosen;
[candidates](../../capabilities/visual-understanding/2026-12-26-quant-finance-candidates.md)) for reading and
summarising; `entity-resolution` (A2) for matching companies and securities across sources.

### E2. Price, volume and quantitative objects

`time-series-forecasting`, `tabular-prediction`, `symbolic-regression` and `causal-inference`
(all omitted; candidates on their pages:
[time series](../../capabilities/time-series-forecasting/2026-12-26-quant-finance-candidates.md),
[tabular](../../capabilities/tabular-prediction/2026-12-26-quant-finance-candidates.md),
[symbolic regression](../../capabilities/symbolic-regression/2026-12-26-quant-finance-candidates.md),
[causal inference](../../capabilities/causal-inference/2026-12-26-quant-finance-candidates.md)). Policy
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

## J. Licence red lines

| Category       | Licences                                                                  | New candidates                                                                                                                                                                                                                                                                          |
| -------------- | ------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Commercial use | Apache-2.0, MIT, BSD-3-Clause                                             | OmniSQL, Arctic-Text2SQL-R1, SQLForge, SQLinguist, Align-SQL, flash-sqlite, Minnow-SQL, SLMAgents, NuExtract3, Qwen3-Coder, splink, dedupe, loglizer, Drain3, HelenGuohx/logbert, bert-log-anomaly-detection, arctic-embed-xs-entity-resolution, NuExtract-2.0-2B and 4B, recordlinkage |
| Conditional    | CC-BY-SA-4.0                                                              | sqlcoder-7b-2                                                                                                                                                                                                                                                                           |
| Non-commercial | CC-BY-NC-4.0                                                              | ReaderLM-v2                                                                                                                                                                                                                                                                             |
| Undeclared     | no licence field; all rights reserved                                     | SiriusAI-Text2SQL-9b and 27b                                                                                                                                                                                                                                                            |
| Read the card  | `other`; a repository licence field of NOASSERTION with a per-parser file | log-analysis-slm-3b-GGUF; logparser (each parser its own licence), loghub (dataset)                                                                                                                                                                                                     |

External deliverables use only the commercial-use row. The conditional row needs the full
text read and its conditions met. Non-commercial and undeclared models stay in internal
research until replaced.

## K. Memory tiers and resident sets

The tier table is on the [2026-12-26 survey, section M](../quant-finance/2026-12-26-quant-finance-model-survey.md#m-memory-tiers-and-resident-sets).
At Q4 every new candidate fits at most 32 GB except `Qwen3-Coder-Next` (about 48 GB, 32 to 64
GB). At Q8, `OmniSQL-14B` and `SiriusAI-Text2SQL-27b` fit at most 32 GB, and
`Qwen3-Coder-30B-A3B-Instruct` (about 34 GB) sits in 32 to 64 GB. At BF16, `OmniSQL-14B` (about
33 GB), `SiriusAI-Text2SQL-27b` (about 60 GB) and `Qwen3-Coder-30B-A3B-Instruct` (about 67 GB)
move up a tier, and `OmniSQL-32B` (about 72 GB) reaches 64 to 96 GB.

Three workload sets for the department:

- **Data production day:** one `web-extraction` or `document-ocr` model, one `text-classification`
  model, a `text-embedding` model and a 7B `query-authoring` model at Q4; all fit together in 32 GB.
- **Production operations:** the log library or classifier, embedding and reranking, and one
  general model for incident questions; a general model at Q4 27 to 35B fits in 32 GB.
- **Analysis:** one general model, `document-ocr`, `entity-relation-extraction` and a tabular
  or time-series model take turns, switched per task.

## L. Excluded and unproved

- Read for the scope: the charter, organisation model, production-quality guide and data map of
  `data-department-recruitment`, and the document index of `data-department-work-guidelines`.
  Other documents and the candidate-dev and worktree copies were not read.
- Not measured: every memory figure is an estimate from the parameter count; no RTX 6000 Pro
  run exists; no candidate was tested on the department's own data or schemas.
- Not verified: the licences of the two undeclared SiriusAI checkpoints; the per-parser
  licences of `logpai/logparser`; the licence of `logpai/loghub`; the `other` licence of
  `log-analysis-slm-3b-GGUF`. `LogIntelligence/LogParser` did not resolve on the GitHub API on
  2026-12-27 and is not listed.
- Excluded: closed models and hosted APIs; this Mac's unified memory; large-scale pretraining;
  the media generation kinds (image, video, music, 3D).
- Not covered: a model the searches did not return; publisher benchmark results are not
  quoted here as host evidence.

## Related pages

- [Quant-finance models for one RTX 6000 Pro (2026-12-26)](../quant-finance/2026-12-26-quant-finance-model-survey.md)
- [Local model survey at 96 GB (2026-12-18)](../../workstation/2026-12-18-local-model-survey-at-96gb.md)
- New capability candidates: [text-to-SQL](../../capabilities/query-authoring/2026-12-27-data-department-candidates.md),
  [entity resolution](../../capabilities/entity-resolution/2026-12-27-data-department-candidates.md),
  [web extraction](../../capabilities/web-extraction/2026-12-27-data-department-candidates.md),
  [log anomaly detection and log parsing](../../capabilities/anomaly-detection/2026-12-27-data-department-candidates.md)
- Capability references: [document-ocr](../../../reference/capabilities/document-ocr.md),
  [speech-recognition](../../../reference/capabilities/speech-recognition.md),
  [text-embedding](../../../reference/capabilities/text-embedding.md),
  [reranking](../../../reference/capabilities/reranking.md),
  [text-classification](../../../reference/capabilities/text-classification.md),
  [text-generation](../../../reference/capabilities/text-generation.md),
  [visual-understanding](../../../reference/capabilities/visual-understanding.md),
  [code-retrieval](../../../reference/capabilities/code-retrieval.md)
