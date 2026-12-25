---
subject: local-models:research:anomaly-detection:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/README.md
---

# Quant-finance candidates for anomaly and drift detection (2026-12-26)

This page records the candidates of the `anomaly-detection` capability that the
[2026-12-26 quant-finance survey](../quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Library licences come from the GitHub API on 2026-12-26. No library or model was run on
this host.

## Candidates

| Project               | Licence                | Note                                     |
| --------------------- | ---------------------- | ---------------------------------------- |
| yzhao062/pyod         | BSD-2-Clause           | outlier detection, many algorithms       |
| seldonio/alibi-detect | other (custom licence) | outlier, adversarial and drift detection |

## Notes

- Both are libraries, not checkpoints: the survey names no weights to download for this
  capability. The effect covers outliers and distribution drift, which `alibi-detect` also
  addresses.
- `alibi-detect` also offers adversarial detection; that belongs with compliance and safety
  (`safety-filtering`), not with this capability.
- `Nixtla/Time-Series-Library`, listed with the deep forecasting libraries under
  `time-series-forecasting`, also carries anomaly-detection implementations.
- No candidate was measured on this host.
