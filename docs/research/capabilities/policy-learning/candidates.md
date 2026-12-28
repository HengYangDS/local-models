---
subject: local-models:research:policy-learning:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Policy learning candidates

Candidates for the `policy-learning` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs at the read dates the surveys name; the
shared method is the [survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

## Reinforcement-learning frameworks

| Project                          | Licence                | Note                                                     |
| -------------------------------- | ---------------------- | -------------------------------------------------------- |
| AI4Finance-Foundation/FinRL      | MIT                    | trading RL framework with market environments and agents |
| AI4Finance-Foundation/FinRL-Meta | MIT                    | market environments                                      |
| TradeMaster-NTU/TradeMaster      | Apache-2.0             | RL trading framework                                     |
| AI4Finance-Foundation/ElegantRL  | other (custom licence) | parallel deep RL library                                 |
| takuseno/d3rlpy                  | MIT                    | offline RL library (CQL, IQL and others)                 |
| kzl/decision-transformer         | MIT                    | Decision Transformer reference code                      |

## Spreadsheet agents

| Model                            | Params | Licence    | Tier | Note                                        |
| -------------------------------- | ------ | ---------- | ---- | ------------------------------------------- |
| Spreadsheet-RL/Spreadsheet-RL-4B | 4.41B  | Apache-2.0 | ≤32  | RL-trained spreadsheet agent; Qwen3-4B base |
| Spreadsheet-RL/Spreadsheet-RL-8B | 8.19B  | Apache-2.0 | ≤32  | larger sibling                              |

## Notes

- Quant decision models are mostly training frameworks rather than downloadable inference
  weights; the survey names no checkpoint for this capability.
- The RTX 6000 Pro card fits training small policy networks, offline RL and simulation; replay
  buffers and simulators take the memory. It is not for online high-frequency trading, and any
  trading decision needs human and risk review.
- `AlphaGPT` and `alphagen`, the RL formula generators listed under
  [symbolic regression](../symbolic-regression/candidates.md), train a
  policy with reinforcement learning; their output, a formula, belongs to `symbolic-regression`.
- Deterministic optimisation solvers (`cvxpy`, OR-Tools) are not a model capability and stay on
  the [quant-finance survey](../../scenarios/quant-finance/survey.md).
- No candidate was run on this host.
- These are reinforcement-learning policies for spreadsheet tasks, not chat models; the effect
  is choosing actions in sequence, which is why they sit under `policy-learning` rather than
  `text-generation`.
- The published results are the authors' benchmark; nothing was run here.
- A spreadsheet agent touches live files; keep a copy and review its actions before use.
- No candidate was measured on this host.
