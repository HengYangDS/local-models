---
subject: local-models:research:anomaly-detection:2026-12-27-data-department-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Data-department candidates for log anomaly detection and log parsing (2026-12-27)

This page records the log-anomaly and log-parsing projects that the
[2026-12-27 data-department survey](../../scenarios/data-department/2026-12-27-data-department-model-survey.md)
names under the `anomaly-detection` capability. Licences, stars and last push come from the
GitHub API read on 2026-12-27; the models' figures come from the Hugging Face API read on the
same day. No project was installed or run on this host.

## Libraries

| Project            | Licence    | Note                                                                                                    |
| ------------------ | ---------- | ------------------------------------------------------------------------------------------------------- |
| logpai/loglizer    | MIT        | learned log anomaly detection toolkit; 1,436 stars; pushed 2024-04-24                                   |
| logpai/Drain3      | MIT        | streaming log template miner; 925 stars; pushed 2025-02-04; GitHub reports NOASSERTION                  |
| logpai/logparser   | per-parser | log parsing toolkit; 2,002 stars; pushed 2025-06-10; its licence file gives each parser its own licence |
| HelenGuohx/logbert | MIT        | log anomaly detection with BERT; 367 stars; pushed 2024-06-21                                           |

## Models

| Model                                   | Params | Licence    | Tier | Note                                             |
| --------------------------------------- | ------ | ---------- | ---- | ------------------------------------------------ |
| AungMoonLord/bert-log-anomaly-detection | 0.11B  | Apache-2.0 | ≤32  | base google-bert/bert-base-uncased; 81 downloads |
| loeee/log-analysis-slm-3b-GGUF          | n/r    | other      | ≤32  | base Qwen/Qwen2.5-3B-Instruct; 323 downloads     |

## Dataset

- `logpai/loghub` (GitHub licence field NOASSERTION; 2,954 stars) — a collection of system log
  datasets for log analytics.

## Notes

- Log parsing with `Drain3` is deterministic and needs no model; the learned part is anomaly
  detection over the parsed templates or the raw log text.
- `loglizer` and `HelenGuohx/logbert` are research code; `HelenGuohx/logbert` was last pushed in 2024. Check that they run on the current Python and PyTorch before adopting them.
- The effect of `anomaly-detection` covers events that depart from a normal pattern; log
  anomaly detection is its log-text case. The numeric candidates `yzhao062/pyod` and
  `seldonio/alibi-detect` are on
  [the 2026-12-26 candidates page](2026-12-26-quant-finance-candidates.md).
- `couchcoding/Logbert` is a log message viewer for log4net and log4j, not anomaly detection,
  and is not a candidate.
- `loeee/log-analysis-slm-3b-GGUF` declares `other` and reports no parameter count; 3B is
  estimated from its base model.
- No candidate was measured on this host.
