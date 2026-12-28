---
subject: local-models:research:policy-learning:2026-12-28-spreadsheet-agent-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Spreadsheet-agent candidates (2026-12-28)

This page records the spreadsheet-agent candidates that the
[2026-12-28 data-department survey](../../scenarios/data-department/2026-12-28-platform-and-operations-model-survey.md)
names under `policy-learning`: a policy that chooses spreadsheet actions in sequence. Parameter
counts and licences come from the Hugging Face API read on 2026-12-28. No model was downloaded or
measured on this host; the tier follows the [survey method](../../../governance/surveys.md).

## Candidates

| Model                            | Params | Licence    | Tier | Note                                        |
| -------------------------------- | ------ | ---------- | ---- | ------------------------------------------- |
| Spreadsheet-RL/Spreadsheet-RL-4B | 4.41B  | Apache-2.0 | ≤32  | RL-trained spreadsheet agent; Qwen3-4B base |
| Spreadsheet-RL/Spreadsheet-RL-8B | 8.19B  | Apache-2.0 | ≤32  | larger sibling                              |

## Notes

- These are reinforcement-learning policies for spreadsheet tasks, not chat models; the effect
  is choosing actions in sequence, which is why they sit under `policy-learning` rather than
  `text-generation`.
- The published results are the authors' benchmark; nothing was run here.
- A spreadsheet agent touches live files; keep a copy and review its actions before use.
- No candidate was measured on this host.
