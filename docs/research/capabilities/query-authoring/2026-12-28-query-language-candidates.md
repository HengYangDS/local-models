---
subject: local-models:research:query-authoring:2026-12-28-query-language-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Query-language candidates: PromQL, LogQL and SQL dialects (2026-12-28)

This page records the query-language candidates that the
[2026-12-28 data-department survey](../../scenarios/data-department/2026-12-28-platform-and-operations-model-survey.md)
names under `query-authoring`. Parameter counts and licences come from the Hugging Face API read
on 2026-12-28. No model was downloaded or measured on this host; the tier follows the
[survey method](../../../governance/surveys.md).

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
