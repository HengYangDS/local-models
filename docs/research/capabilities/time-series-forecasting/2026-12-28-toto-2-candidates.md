---
subject: local-models:research:time-series-forecasting:2026-12-28-toto-2-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Toto 2.0 candidates (2026-12-28)

This page records the Toto 2.0 family that the
[2026-12-28 data-department survey](../../scenarios/data-department/2026-12-28-platform-and-operations-model-survey.md)
names under `time-series-forecasting`. Parameter counts and licences come from the Hugging Face
API read on 2026-12-28. No model was downloaded or measured on this host; the tier follows the
[survey method](../../../governance/surveys.md).

## Candidates

| Model                    | Params | Licence    | Tier | Note                       |
| ------------------------ | ------ | ---------- | ---- | -------------------------- |
| Datadog/Toto-2.0-4m      | 4.1M   | Apache-2.0 | ≤32  | smallest                   |
| Datadog/Toto-2.0-22m     | 22M    | Apache-2.0 | ≤32  |                            |
| Datadog/Toto-2.0-313m    | 313M   | Apache-2.0 | ≤32  |                            |
| Datadog/Toto-2.0-1B      | 1.04B  | Apache-2.0 | ≤32  |                            |
| Datadog/Toto-2.0-2.5B    | 2.45B  | Apache-2.0 | ≤32  | largest of the open family |
| Datadog/Toto-2.0-2.5B-FT | 2.45B  | Apache-2.0 | ≤32  | fine-tuned sibling         |

## Notes

- Toto 2.0 is the 2026-04 generation of Datadog's multivariate forecasting family, from 4m to
  2.5B parameters; Toto-Open-Base-1.0 on the 2026-12-26 page is the earlier generation.
- The models forecast numeric series; they do not replace econometric models or a backtest.
- No candidate was measured on this host.
