---
subject: local-models:research:time-series-forecasting:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Time-series forecasting candidates

Candidates for the `time-series-forecasting` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs at the read dates the surveys name; the
shared method is the [survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

## Time-series foundation models

| Model                                         | Params | Licence                                | Tier | Note                    |
| --------------------------------------------- | ------ | -------------------------------------- | ---- | ----------------------- |
| amazon/chronos-3                              | 0.47B  | Apache-2.0                             | ≤32  | probabilistic zero-shot |
| amazon/chronos-bolt-base                      | 0.21B  | Apache-2.0                             | ≤32  |                         |
| google/timesfm-2.5-200m-pytorch               | 0.23B  | Apache-2.0                             | ≤32  |                         |
| google/timesfm-3.0-pytorch                    | 0.33B  | other (TimesFM non-commercial licence) | ≤32  | internal research only  |
| ibm-granite/granite-timeseries-patchtst-fm-r2 | 0.38B  | OpenMDW-1.0                            | ≤32  |                         |
| ibm-granite/granite-timeseries-ttm-r3         | 1.4M   | Apache-2.0                             | ≤32  |                         |
| mistralai/Timestral-209M                      | 0.21B  | other (modified MIT per card)          | ≤32  |                         |
| thuml/sundial-base-128m                       | 0.13B  | Apache-2.0                             | ≤32  |                         |
| Datadog/Toto-Open-Base-1.0                    | 0.15B  | Apache-2.0                             | ≤32  |                         |
| AutonLab/MOMENT-1-large                       | 0.35B  | MIT                                    | ≤32  |                         |
| time-series-foundation-models/Lag-Llama       | 2.4M   | Apache-2.0                             | ≤32  |                         |
| salesforce/moirai-2.0-R-small                 | 11M    | CC-BY-NC-4.0                           | ≤32  | non-commercial          |
| salesforce/moirai-1.1-R-base                  | 91M    | CC-BY-NC-4.0                           | ≤32  | non-commercial          |

## Financial candlestick model

| Model                           | Params | Licence | Tier | Note                                     |
| ------------------------------- | ------ | ------- | ---- | ---------------------------------------- |
| NeoQuasar/Kronos-base           | 102M   | MIT     | ≤32  | K-line (OHLCV) sequence foundation model |
| NeoQuasar/Kronos-small          | 24.7M  | MIT     | ≤32  |                                          |
| NeoQuasar/Kronos-mini           | 4.1M   | MIT     | ≤32  |                                          |
| NeoQuasar/Kronos-Tokenizer-base | 4.0M   | MIT     | ≤32  | tokeniser used with the models above     |

Code: `shiyu-coder/Kronos` (MIT). Not measured on this host.

## Deep forecasting libraries (training code, not weights)

| Project                            | Licence    | Note                                                                       |
| ---------------------------------- | ---------- | -------------------------------------------------------------------------- |
| Nixtla/neuralforecast              | Apache-2.0 | PatchTST, iTransformer, N-HiTS, TFT, TimeMixer and others with one trainer |
| thuml/Time-Series-Library          | MIT        | long-horizon forecasting and anomaly-detection implementations             |
| yuqinie98/PatchTST                 | Apache-2.0 | reference implementation                                                   |
| Nixtla/statsforecast               | Apache-2.0 | classical statistical baselines                                            |
| ibm-granite/granite-tsfm           | Apache-2.0 | IBM's time-series foundation model code                                    |
| amazon-science/chronos-forecasting | Apache-2.0 | Chronos code                                                               |
| google-research/timesfm            | Apache-2.0 | code only; the weights licence is separate                                 |
| SalesforceAIResearch/uni2ts        | Apache-2.0 | Moirai code (weights CC-BY-NC-4.0)                                         |

Their parameter counts are in the millions: the card's memory goes to data and batch size, not
to weights.

## Toto 2.0

| Model                    | Params | Licence    | Tier | Note                       |
| ------------------------ | ------ | ---------- | ---- | -------------------------- |
| Datadog/Toto-2.0-4m      | 4.1M   | Apache-2.0 | ≤32  | smallest                   |
| Datadog/Toto-2.0-22m     | 22M    | Apache-2.0 | ≤32  |                            |
| Datadog/Toto-2.0-313m    | 313M   | Apache-2.0 | ≤32  |                            |
| Datadog/Toto-2.0-1B      | 1.04B  | Apache-2.0 | ≤32  |                            |
| Datadog/Toto-2.0-2.5B    | 2.45B  | Apache-2.0 | ≤32  | largest of the open family |
| Datadog/Toto-2.0-2.5B-FT | 2.45B  | Apache-2.0 | ≤32  | fine-tuned sibling         |

## Notes

- All the foundation models fit the at most 32 GB tier. They output probability distributions
  for volatility, volume and macro series; they do not replace econometric models, and any use
  needs out-of-sample validation.
- TimesFM 3.0 and the two Moirai models are non-commercial.
- The deep forecasting libraries are training code, not a capability. `thuml/Time-Series-Library`
  also carries anomaly-detection implementations, which belong to `anomaly-detection`.
- No candidate was measured on this host.
- Toto 2.0 is the 2026-04 generation of Datadog's multivariate forecasting family, from 4m to
  2.5B parameters; Toto-Open-Base-1.0 on the 2026-12-26 page is the earlier generation.
- The models forecast numeric series; they do not replace econometric models or a backtest.
- No candidate was measured on this host.
