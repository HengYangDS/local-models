---
subject: local-models:research:symbolic-regression:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Symbolic regression and alpha mining candidates

Candidates for the `symbolic-regression` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs at the read dates the surveys name; the
shared method is the [survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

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
