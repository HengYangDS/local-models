---
subject: local-models:research:query-authoring:2026-12-27-data-department-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Data-department candidates for SQL query authoring (2026-12-27)

This page records the SQL candidates of the `query-authoring` capability that the
[2026-12-27 data-department survey](../../scenarios/data-department/2026-12-27-data-department-model-survey.md)
names. Parameter counts and licences come from the Hugging Face API read on 2026-12-27. No model
was downloaded or measured on this host; the tier and weight estimates follow the
[survey method](../../../governance/surveys.md). The capability was named `text-to-sql` when
this page was written; it is now `query-authoring`.

## Candidates

| Model                                     | Params            | Licence      | Tier position                                    | Note                             |
| ----------------------------------------- | ----------------- | ------------ | ------------------------------------------------ | -------------------------------- |
| seeklhy/OmniSQL-7B                        | 7.62B             | Apache-2.0   | ≤32                                              | OmniSQL family                   |
| seeklhy/OmniSQL-14B                       | 14.77B            | Apache-2.0   | ≤32 at Q8 about 16 GB; 32 to 64 at BF16 about 33 | OmniSQL family                   |
| seeklhy/OmniSQL-32B                       | 32.76B            | Apache-2.0   | ≤32 at Q4 about 20 GB; 64 to 96 at BF16 about 72 | OmniSQL family                   |
| Snowflake/Arctic-Text2SQL-R1-7B           | 7.62B             | Apache-2.0   | ≤32                                              | base Qwen2.5-Coder-7B-Instruct   |
| defog/sqlcoder-7b-2                       | 6.74B             | CC-BY-SA-4.0 | ≤32                                              | 2024 model                       |
| sriksven/SQLForge-7B                      | 7.62B             | Apache-2.0   | ≤32                                              | base Qwen2.5-7B-Instruct         |
| Aureliolo/SQLinguist-4B                   | 4.54B             | Apache-2.0   | ≤32                                              | base Qwen3.5-4B                  |
| veyc/Align-SQL-3B                         | 3.09B             | Apache-2.0   | ≤32                                              |                                  |
| AlioLeuchtmann/flash-sqlite-4b            | 4.54B             | Apache-2.0   | ≤32                                              | base Qwen3.5-4B; SQLite in name  |
| cubehugging/Minnow-SQL-0.5B               | 0.49B             | Apache-2.0   | ≤32                                              | base Qwen2.5-Coder-0.5B-Instruct |
| slmagents/SLMAgents-Text2SQL-R1-1.5B      | 1.54B             | Apache-2.0   | ≤32                                              | base Qwen2.5-Coder-1.5B-Instruct |
| xian-tan/SiriusAI-Text2SQL-27b-agentic-v1 | 27.36B            | undeclared   | ≤32 at Q4 about 16 GB; 32 to 64 at BF16 about 60 | agentic; no licence field        |
| xian-tan/SiriusAI-Text2SQL-9b-agentic-v1  | 9.41B             | undeclared   | ≤32                                              | agentic; no licence field        |
| Qwen/Qwen3-Coder-30B-A3B-Instruct         | 30.53B, 3B active | Apache-2.0   | ≤32 at Q4 about 18 GB                            | general code model; writes SQL   |
| Qwen/Qwen3-Coder-Next                     | 79.67B            | Apache-2.0   | 32 to 64 at Q4 about 48 GB                       | general code model; writes SQL   |

## Notes

- All candidates are Apache-2.0 except `defog/sqlcoder-7b-2` (CC-BY-SA-4.0, the conditional
  row) and the two `xian-tan/SiriusAI-Text2SQL-*` checkpoints, whose card declares no licence:
  all rights stay with the author.
- The general code models `Qwen/Qwen3-Coder-30B-A3B-Instruct` and `Qwen/Qwen3-Coder-Next` also
  write SQL; `code-completion` is omitted because coding agents write code, so these two are
  listed for comparison.
- `Snowflake/Arctic-Text2SQL-R1-7B` and `seeklhy/OmniSQL-7B` had 11,950 and 2,226 downloads on
  the API read; `defog/sqlcoder-7b-2` had 4,016 and the two Qwen3-Coder models 1,399,968 and
  346,165. Most of the small 2026 checkpoints had from 15 to 200 downloads.
- `AlioLeuchtmann/flash-sqlite-4b` names SQLite in its id; the target dialect of the other
  checkpoints was not checked. Large-schema accuracy and the department's dialects (for
  example DolphinDB) were not tested.
- A general text model can draft a query from a schema in context; nothing here compares it
  with a fine-tuned SQL model.
- No candidate was measured on this host or on the department's own schemas.
