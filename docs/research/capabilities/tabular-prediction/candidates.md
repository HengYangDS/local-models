---
subject: local-models:research:tabular-prediction:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Tabular prediction candidates

Candidates for the `tabular-prediction` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs at the read dates the surveys name; the
shared method is the [survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

## Candidates

| Model                                   | Params | Licence                                | Tier | Note                                              |
| --------------------------------------- | ------ | -------------------------------------- | ---- | ------------------------------------------------- |
| Prior-Labs/tabpfn_3_5                   | ~100M  | other (TabPFN licence, non-commercial) | ≤32  | small-sample classification and regression        |
| general-forecast/tabicl-v2-classifier   | 27.6M  | BSD-3-Clause                           | ≤32  | classification; a regressor variant exists        |
| nvidia/Kumo-Tabular                     | ~4.2B  | OpenMDW-1.1                            | ≤32  | BF16 about 9 GB; tabular prediction               |
| XGBoost, LightGBM, CatBoost (libraries) | —      | Apache-2.0, MIT, Apache-2.0            | CPU  | the practical baseline for credit and risk models |

## Notes

- The three foundation models fit the at most 32 GB tier; the boosted-tree libraries run on
  the CPU and are the practical baseline.
- `Prior-Labs/tabpfn_3_5` is non-commercial.
- Symbolic formulas and alpha mining belong to `symbolic-regression`; forecasting series
  belongs to `time-series-forecasting`.
- No candidate was measured on this host.
