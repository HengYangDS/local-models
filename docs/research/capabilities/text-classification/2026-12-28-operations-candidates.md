---
subject: local-models:research:text-classification:2026-12-28-operations-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Operations candidates: alert triage, incident labels, log and data-quality labels (2026-12-28)

This page records the alert-triage, SRE, log and data-quality classification candidates that
the
[2026-12-28 data-department survey](../../scenarios/data-department/2026-12-28-platform-and-operations-model-survey.md)
names under `text-classification`. Parameter counts and licences come from the Hugging Face API
read on 2026-12-28. No model was downloaded or measured on this host; the tier follows the
[survey method](../../../governance/surveys.md).

## Candidates

| Model                                                      | Params | Licence    | Tier                  | Note                                |
| ---------------------------------------------------------- | ------ | ---------- | --------------------- | ----------------------------------- |
| bismigel/o11y-alert-tuner-4b                               | 4B     | Apache-2.0 | ≤32                   | triage assistant; proposes changes  |
| akashkuushwahaa/oncall-triage-qwen3-0.6b-GGUF              | 0.60B  | Apache-2.0 | ≤32                   | names one of 10 faults, or unknown  |
| rachitst/oncall-ai-incident-classifier                     | 0.49B  | Apache-2.0 | ≤32                   | on-call incident classifier         |
| mradermacher/gemma-4-E4B-it-SRE-GGUF                       | n/r    | Apache-2.0 | ≤32                   | SRE assistant                       |
| aywengo/kafka-sre-gemma4-31b-gguf                          | 31B    | Apache-2.0 | ≤32 at Q4 about 19 GB | Kafka SRE                           |
| Dumi2025/log-anomaly-detection-model-new                   | 0.12B  | undeclared | ≤32                   | log anomaly classifier              |
| mradermacher/llama-3.2-3b-sys-log-analysis-v1-GGUF         | 3B     | undeclared | ≤32                   | system log analysis                 |
| kenhktsui/llm-data-textbook-quality-fasttext-classifier-v2 | n/r    | MIT        | ≤32                   | fastText data-quality classifier    |
| SangeetaU/data-quality-judge                               | n/r    | Apache-2.0 | ≤32                   | data-quality judge; Qwen3.5-4B base |

| HyperionGrayAI/cybermodels-soc-detection-siem-8b | 8B | Apache-2.0 | ≤32 | SOC detection; Qwen3-8B base |
| srandev/siem-triage-35b-th | 35.11B | Apache-2.0 | ≤32 at Q4 about 21 GB | SIEM triage |

## Notes

- A closed label set — alert severity, fault name, root-cause class, quality verdict — is
  this capability; a free-text explanation of the same event is `text-generation`.
- Log anomaly detection also appears on the
  [log anomaly page](../anomaly-detection/2026-12-27-data-department-candidates.md); the
  classifier here is the label-producing part.
- `akashkuushwahaa/oncall-triage-qwen3-0.6b-GGUF` names ten faults from one demo application
  and returns `unknown` otherwise; it is a pattern, not a general model.
- `Dumi2025/log-anomaly-detection-model-new` and
  `mradermacher/llama-3.2-3b-sys-log-analysis-v1-GGUF` declare no licence field.
- No candidate was measured on this host or on the department's own alerts.
