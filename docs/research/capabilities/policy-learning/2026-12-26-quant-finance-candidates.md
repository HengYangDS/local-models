---
subject: local-models:research:policy-learning:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Quant-finance candidates for policy learning (2026-12-26)

This page records the candidates of the `policy-learning` capability that the
[2026-12-26 quant-finance survey](../../scenarios/quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Library licences come from the GitHub API on 2026-12-26. No library was run on this host.

## Candidates

| Project                          | Licence                | Note                                                     |
| -------------------------------- | ---------------------- | -------------------------------------------------------- |
| AI4Finance-Foundation/FinRL      | MIT                    | trading RL framework with market environments and agents |
| AI4Finance-Foundation/FinRL-Meta | MIT                    | market environments                                      |
| TradeMaster-NTU/TradeMaster      | Apache-2.0             | RL trading framework                                     |
| AI4Finance-Foundation/ElegantRL  | other (custom licence) | parallel deep RL library                                 |
| takuseno/d3rlpy                  | MIT                    | offline RL library (CQL, IQL and others)                 |
| kzl/decision-transformer         | MIT                    | Decision Transformer reference code                      |

## Notes

- Quant decision models are mostly training frameworks rather than downloadable inference
  weights; the survey names no checkpoint for this capability.
- The RTX 6000 Pro card fits training small policy networks, offline RL and simulation; replay
  buffers and simulators take the memory. It is not for online high-frequency trading, and any
  trading decision needs human and risk review.
- `AlphaGPT` and `alphagen`, the RL formula generators listed under
  [symbolic regression](../symbolic-regression/2026-12-26-quant-finance-candidates.md), train a
  policy with reinforcement learning; their output, a formula, belongs to `symbolic-regression`.
- Deterministic optimisation solvers (`cvxpy`, OR-Tools) are not a model capability and stay on
  the [quant-finance survey](../../scenarios/quant-finance/2026-12-26-quant-finance-model-survey.md).
- No candidate was run on this host.
