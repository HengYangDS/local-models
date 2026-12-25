# Design: quant-finance capabilities

## Context

A capability is the job a local model does on this host, named for its effect for the caller
(`catalog/capabilities.toml`). The catalog has 33: 15 chosen, 2 untested and 16 omitted. The
2026-12-26 quant-finance survey maps the model kinds a quant department uses onto capabilities,
libraries, benchmarks and tools; six of those kinds have no capability. The owner said those
kinds should become new capabilities and their research should sit under the capability.

## Goals / Non-Goals

**Goals.** Every model kind the survey names maps to exactly one capability, or is explicitly
named as something that is not a capability. Each new capability has an entry, a research
directory and a line in the indexes. No table is duplicated between the scenario page and a
capability page.

**Non-goals.** Choosing or installing a model; measuring anything on the RTX 6000 Pro card or
on this host; adding reference pages for omitted capabilities; changing an existing capability.

## Decisions

- **Six new capabilities, all `omitted`.** Each is a distinct effect with a different output
  the caller gets: named spans and relations; an abnormal-point or drift flag; an explicit
  formula; a causal effect or graph; an action policy; redacted text. None has a model on this
  host, so `chosen` and `untested` do not apply, and the `reason` follows the wording of the
  existing omitted prediction capabilities. Adding an entry now keeps the taxonomy complete
  before anyone installs a model, the same way the seven outside-catalog kinds were added as
  `omitted` on 2026-12-18.
- **What is not a capability.** Fine-tuning bases are training inputs; deep-forecasting
  projects, RL training code and the anomaly libraries' algorithms are training code or
  libraries; `cvxpy` and OR-Tools are deterministic solvers, not a model; benchmarks are
  evaluation data. They stay in the scenario survey and name no capability.
- **One owner for each model list.** The candidate table of each new capability moves to
  `docs/research/<capability>/2026-12-26-quant-finance-candidates.md`; the survey links it.
- **Overlap fixes.** `blink-code-16M` is listed once, under retrieval (`code-retrieval`). A1
  owns extraction of a document to structured text and D1 the reasoning over the document. The
  fine-tuning bases move from Text signals to Development support as training input. The
  adversarial-detection part of `alibi-detect` is named under safety filtering, not anomaly
  detection. Alpha mining is listed under `symbolic-regression` with its RL training noted
  under `policy-learning`. FinanceMTEB is named as a `text-embedding` benchmark.
- **Research for existing omitted capabilities stays in the scenario page.** Translation,
  time-series forecasting, tabular prediction and safety filtering already have catalog entries;
  their quant-finance candidates are not duplicated or moved.

## Risks / Trade-offs

- The catalog now lists an omitted capability with only libraries behind it (anomaly
  detection, symbolic regression, causal inference) or only training frameworks (policy
  learning). The reason says so, and the research pages state that no weights were named.
- Nobody consumes these capabilities; the entries mark the taxonomy, as the other omitted
  entries do.
- The scenario page becomes shorter and depends on the six capability pages; a reader who opens
  only the scenario page sees links rather than rows.

## Open questions

- Whether any of the six gains a consumer and an installed model; none is planned.
- The paraphrased claims in the scenario survey's own prose were not re-measured.
