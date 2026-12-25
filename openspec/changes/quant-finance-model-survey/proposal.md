## Why

The repository's research pages cover each capability the host serves, and the 96 GB survey of
2026-12-18 lists candidates by general capability. Neither gathers the model kinds a
quant-finance department needs into one place: the finance-tuned small classifiers and LLMs,
finance embeddings, candlestick and time-series foundation models, tabular models,
reinforcement-learning and optimisation tools, factor mining, causal inference, benchmarks and
guardrails. The owner asked for that coverage; the survey of the reference HTML page had it in
part, and `docs/research/` had none of it.

## What Changes

- A new research page `docs/research/quant-finance/2026-12-26-quant-finance-model-survey.md`
  maps quant-finance model kinds to open-weight models on one RTX 6000 Pro card, with licence,
  parameter count and memory tier for each, and names what is unproved.
- `docs/research/README.md` gains a "By scenario" section pointing at the page; `docs/README.md`
  says documents are grouped by capability or scenario.

## Capabilities

### New Capabilities

None: a dated research record; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/quant-finance/2026-12-26-quant-finance-model-survey.md`, new
- `docs/research/quant-finance/README.md`, new
- `docs/research/README.md`, `docs/README.md`
