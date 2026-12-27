## Context

The data department's charter (`~/projects/data-department-recruitment`, read 2026-12-27) says
the department turns data clues from external sources, exchanges, terminals, vendors, its own
systems and research feedback into data assets that research, trading, operations and
management trust. Its organisation model has three cross-cutting functions (paradigm research,
product governance, operations delivery) and six verticals: information collection, development
and production, analysis and modelling, data science, platform engineering and infrastructure.
The production-quality guide separates the data-quality-check state from the consumable state
and runs a calendar of pre-release, running, post-release, pre-open and post-close checks.

The 2026-12-26 quant-finance survey maps quant research, trading, compliance and evaluation.
It has no section for production operations, web extraction, database querying, record linkage
or log anomaly detection; or log anomaly detection; the 2026-12-26 survey's inclusion list leaves `computer-use` out,
though the department's information-collection seats name web, mobile-app and mini-program
automation.

## Goals / Non-Goals

**Goals.** Every data-department function maps to capabilities or is named as not a model job;
each new capability has an entry with a reason, a research directory and a candidate page; the
existing capability pages are linked, not copied.

**Non-Goals.** Downloading or measuring any model; changing a catalog model choice or consumer;
editing the dated 2026-12-26 survey or its candidate pages; keeping the HTML artifact in Git.

## Decisions

- **A new scenario group `docs/research/data-department/`.** It sits beside `quant-finance`
  and refers to the 2026-12-26 survey for the capabilities both share.
- **Three new capabilities, all `omitted`.** `text-to-sql` (a query over a schema),
  `entity-resolution` (deciding whether two records are the same entity across sources) and
  `web-extraction` (turning a web page into structured records or clean text). Log anomaly
  detection is the existing `anomaly-detection` capability, whose effect already covers
  events that depart from a normal pattern; its log candidates go on a new dated page under
  that capability rather than a near-duplicate entry. `computer-use` already exists as
  `untested` with `fara-1-5-4b`; the survey names the browser-automation candidates and
  points at that capability instead of adding a second one.
- **Library-only kinds stay libraries.** Pipeline orchestration (Airflow, Temporal, Dagster),
  DQC tools, lineage and catalog tools, and databases are not model capabilities; they are
  named in the scenario page as tools a model sits beside.
- **Metadata, not measurements.** Parameter counts and licences come from the Hugging Face and
  GitHub APIs read on 2026-12-27; memory tiers are estimates from parameter counts by the same
  rule as the 2026-12-26 pages. No model was downloaded or measured.

## Risks / Trade-offs

- The survey covers what the two read repositories describe; other data-department documents
  were not read.
- Some new candidates are libraries or very small community models with an unproved fit; the
  candidate pages say so.
- The scenario page links the 2026-12-26 capability pages; a reader who opens only one page
  sees links.
