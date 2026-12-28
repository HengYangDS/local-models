---
subject: local-models:research:query-authoring:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Query authoring candidates

Candidates for the `query-authoring` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs at the read dates the surveys name; the
shared method is the [survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

## SQL query authoring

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

## Monitoring and logging queries

| Model                               | Params | Licence    | Tier                                             | Note                                                     |
| ----------------------------------- | ------ | ---------- | ------------------------------------------------ | -------------------------------------------------------- |
| grafanalabs/o11y-1-flash            | 27.78B | Apache-2.0 | 32–64 at BF16 about 61 GB; ≤32 at Q8 about 31 GB | vision-language agent; queries, dashboards and incidents |
| AsyncBuilds/qwen3-1.7b-promql       | 1.7B   | Apache-2.0 | ≤32                                              | QLoRA on Qwen3-1.7B, about 6,400 PromQL instructions     |
| lazos/qwen3-0.6b-promql             | 0.60B  | Apache-2.0 | ≤32                                              | PromQL from natural language                             |
| lazos/lfm2.5-350m-promql            | 0.35B  | other      | ≤32                                              | PromQL; read the LFM licence                             |
| NiekWork/gemma-3-12b-logql-finetune | 12B    | Apache-2.0 | ≤32                                              | LogQL fine-tune                                          |
| nl-to-logql/llama-3.1-logql         | 8B     | llama3     | ≤32                                              | experimental LogQL, Hermes-3 Llama 3.1 8B base           |
| nl-to-logql/gemma-2-logql           | 9B     | gemma      | ≤32                                              | experimental LogQL, Gemma 2 9B base                      |

## SQL dialects

| Model                                     | Params | Licence    | Tier position                                    | Note                                      |
| ----------------------------------------- | ------ | ---------- | ------------------------------------------------ | ----------------------------------------- |
| antgroup/Agentar-Scale-SQL-Generation-32B | 32.76B | Apache-2.0 | ≤32 at Q4 about 20 GB; 64–96 at BF16 about 72 GB | base OmniSQL-32B                          |
| CMBTech/CMB-Qwen3-8B-Flinksql             | 8.19B  | Apache-2.0 | ≤32                                              | Flink SQL Q&A, generation and translation |
| rakshith2631/Qwen3_clickhouse_sql_coder   | 4.61B  | Apache-2.0 | ≤32                                              | ClickHouse SQL                            |
| vishprometa/clickhouse-qwen3-1.7b-gguf    | n/r    | undeclared | ≤32                                              | ClickHouse variant; no licence field      |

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
- `grafanalabs/o11y-1-flash-gguf` (2,181 downloads) and `grafanalabs/o11y-1-flash-fp8`
  (493 downloads) are quantised repositories of the same model and licence.
- The monitoring models write a query from a description; a page that needs the live metric
  catalogue is a tool-use job, not a single call. `grafanalabs/o11y-1-flash` is the only
  official vendor model in this group and spans queries, dashboards and incident work.
- The PromQL and LogQL fine-tunes are small community projects with from 8 to 140 downloads on
  the API read; they are candidates, not qualified models.
- `nl-to-logql` models use Llama and Gemma licences, not Apache-2.0; `lazos/lfm2.5-350m-promql`
  declares `other`.
- SQL dialect coverage is per model: Flink SQL and ClickHouse are named by their cards; the
  other dialects were not checked. The SQL rows that the 2026-12-27 page already lists are not
  repeated here.
- No candidate was measured on this host.
