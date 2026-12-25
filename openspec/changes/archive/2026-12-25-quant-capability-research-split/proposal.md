# Quant-capability research split

## Why

The 2026-12-26 quant-finance survey still holds the candidate tables of four existing omitted
capabilities: translation, time-series forecasting, tabular prediction and safety filtering.
The six capabilities added on the same day already keep their candidates under
`docs/research/<capability>/`. Moving the four makes the research index complete by
capability, and leaves the scenario page as a map that links out.

## What Changes

- Four capability research directories under `docs/research/` for `translation`,
  `time-series-forecasting`, `tabular-prediction` and `safety-filtering`, each with an index
  and a dated candidate page taken from the survey.
- The survey links those four pages instead of carrying their tables; the prediction and
  compliance sections lose the moved tables.
- `docs/research/README.md` lists the four under "By capability"; the reference capabilities
  index names them; `CHANGELOG.md` records the move.

## Capabilities

### New Capabilities

None: catalog entries and dated research pages; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/translation/` (new), `docs/research/time-series-forecasting/` (new),
  `docs/research/tabular-prediction/` (new), `docs/research/safety-filtering/` (new)
- `docs/research/quant-finance/2026-12-26-quant-finance-model-survey.md`
- `docs/research/README.md`, `docs/reference/capabilities/README.md`, `CHANGELOG.md`
