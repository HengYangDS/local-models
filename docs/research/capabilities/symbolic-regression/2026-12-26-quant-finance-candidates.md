---
subject: local-models:research:symbolic-regression:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Quant-finance candidates for symbolic regression and alpha mining (2026-12-26)

This page records the candidates of the `symbolic-regression` capability that the
[2026-12-26 quant-finance survey](../../scenarios/quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Library licences come from the GitHub API on 2026-12-26. No library or model was run on
this host.

## Candidates

| Project                | Licence              | Note                                             |
| ---------------------- | -------------------- | ------------------------------------------------ |
| MilesCranmer/PySR      | Apache-2.0           | symbolic regression; candidate alpha expressions |
| trevorstephens/gplearn | BSD-3-Clause         | genetic-programming symbolic features            |
| imbue-bit/AlphaGPT     | Apache-2.0           | RL alpha-factor factory                          |
| ICT-FinD-Lab/alphagen  | licence not declared | RL formulaic alpha generation                    |

## Notes

- The effect named by the capability is searching for an explicit formula that fits a numeric
  target; in quant finance that is factor or alpha mining.
- `AlphaGPT` and `alphagen` generate formulaic alphas by reinforcement learning. They are listed
  here for the formula they produce; their training side is `policy-learning`.
- Predictors such as boosted trees belong to `tabular-prediction`; they predict without giving a
  formula.
- `ICT-FinD-Lab/alphagen` declares no licence, so all rights stay with its author.
- No candidate was measured on this host. A formula that fits history can be spurious; validate
  every candidate alpha out of sample and in a backtest before use.
