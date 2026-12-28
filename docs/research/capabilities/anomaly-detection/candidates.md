---
subject: local-models:research:anomaly-detection:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Anomaly detection candidates

Candidates for the `anomaly-detection` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs at the read dates the surveys name; the
shared method is the [survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

## Outlier and drift detection

| Project               | Licence                | Note                                     |
| --------------------- | ---------------------- | ---------------------------------------- |
| yzhao062/pyod         | BSD-2-Clause           | outlier detection, many algorithms       |
| seldonio/alibi-detect | other (custom licence) | outlier, adversarial and drift detection |

## Log parsing and log anomaly libraries

| Project            | Licence    | Note                                                                                                    |
| ------------------ | ---------- | ------------------------------------------------------------------------------------------------------- |
| logpai/loglizer    | MIT        | learned log anomaly detection toolkit; 1,436 stars; pushed 2024-04-24                                   |
| logpai/Drain3      | MIT        | streaming log template miner; 925 stars; pushed 2025-02-04; GitHub reports NOASSERTION                  |
| logpai/logparser   | per-parser | log parsing toolkit; 2,002 stars; pushed 2025-06-10; its licence file gives each parser its own licence |
| HelenGuohx/logbert | MIT        | log anomaly detection with BERT; 367 stars; pushed 2024-06-21                                           |

## Log anomaly models

| Model                                   | Params | Licence    | Tier | Note                                             |
| --------------------------------------- | ------ | ---------- | ---- | ------------------------------------------------ |
| AungMoonLord/bert-log-anomaly-detection | 0.11B  | Apache-2.0 | ≤32  | base google-bert/bert-base-uncased; 81 downloads |
| loeee/log-analysis-slm-3b-GGUF          | n/r    | other      | ≤32  | base Qwen/Qwen2.5-3B-Instruct; 323 downloads     |

## Log datasets

- `logpai/loghub` (GitHub licence field NOASSERTION; 2,954 stars) — a collection of system log
  datasets for log analytics.

## Notes

- Both are libraries, not checkpoints: the survey names no weights to download for this
  capability. The effect covers outliers and distribution drift, which `alibi-detect` also
  addresses.
- `alibi-detect` also offers adversarial detection; that belongs with compliance and safety
  (`safety-filtering`), not with this capability.
- `thuml/Time-Series-Library`, listed with the deep forecasting libraries on the
  [time-series-forecasting candidates page](../time-series-forecasting/candidates.md)
  (training code, not a capability), also carries anomaly-detection implementations.
- No candidate was measured on this host.
- Log parsing with `Drain3` is deterministic and needs no model; the learned part is anomaly
  detection over the parsed templates or the raw log text.
- `loglizer` and `HelenGuohx/logbert` are research code; `HelenGuohx/logbert` was last pushed in 2024. Check that they run on the current Python and PyTorch before adopting them.
- The effect of `anomaly-detection` covers events that depart from a normal pattern; log
  anomaly detection is its log-text case. The numeric candidates `yzhao062/pyod` and
  `seldonio/alibi-detect` are on
  [the outlier and drift section](#outlier-and-drift-detection).
- `couchcoding/Logbert` is a log message viewer for log4net and log4j, not anomaly detection,
  and is not a candidate.
- `loeee/log-analysis-slm-3b-GGUF` declares `other` and reports no parameter count; 3B is
  estimated from its base model.
- No candidate was measured on this host.
