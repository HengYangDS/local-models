---
subject: local-models:research:text-classification:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-classification.md
---

# Text classification candidates

Candidates for the `text-classification` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs read on 2026-12-26 and 2026-12-28; the shared method is the
[survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

## Finance classifiers

| Model                             | Params | Licence         | Tier | Note                                             |
| --------------------------------- | ------ | --------------- | ---- | ------------------------------------------------ |
| ProsusAI/finbert                  | 0.11B  | CC-BY-NC-SA-4.0 | ≤32  | English financial-news sentiment; non-commercial |
| yiyanghkust/finbert-tone          | n/r    | undeclared      | ≤32  | English tone; the card gives no size             |
| yiyanghkust/finbert-tone-chinese  | 0.10B  | Apache-2.0      | ≤32  | Chinese tone                                     |
| bardsai/finance-sentiment-zh-base | 0.10B  | Apache-2.0      | ≤32  | Chinese sentiment                                |
| ahmedrachid/FinancialBERT         | n/r    | undeclared      | ≤32  | English sentiment; the card gives no size        |
| nlpaueb/sec-bert-base             | ~0.11B | CC-BY-SA-4.0    | ≤32  | US SEC filing classification                     |
| nbroad/ESG-BERT                   | 0.11B  | undeclared      | ≤32  | ESG topic classification                         |

## Operations: alerts, incidents, logs and data quality

| Model                                                      | Params | Licence    | Tier | Note                                          |
| ---------------------------------------------------------- | ------ | ---------- | ---- | --------------------------------------------- |
| bismigel/o11y-alert-tuner-4b                               | 4B     | Apache-2.0 | ≤32  | triage assistant; proposes changes            |
| akashkuushwahaa/oncall-triage-qwen3-0.6b-GGUF              | 0.60B  | Apache-2.0 | ≤32  | names one of 10 faults, or unknown            |
| rachitst/oncall-ai-incident-classifier                     | 0.49B  | Apache-2.0 | ≤32  | on-call incident classifier                   |
| Sandeshparjanya/k8s-rca-qwen3.5-4b-GGUF                    | 4B     | Apache-2.0 | ≤32  | Kubernetes pod-failure root cause, 15 classes |
| Dumi2025/log-anomaly-detection-model-new                   | 0.12B  | undeclared | ≤32  | log anomaly classifier                        |
| mradermacher/llama-3.2-3b-sys-log-analysis-v1-GGUF         | 3B     | undeclared | ≤32  | system log analysis                           |
| kenhktsui/llm-data-textbook-quality-fasttext-classifier-v2 | n/r    | MIT        | ≤32  | fastText data-quality classifier              |
| SangeetaU/data-quality-judge                               | n/r    | Apache-2.0 | ≤32  | data-quality judge; Qwen3.5-4B base           |
| TextLayerAI/qwen3.5-0.8b-xbrl-tagging-lora                 | 0.8B   | Apache-2.0 | ≤32  | XBRL tagging; 139-concept set                 |

## Notes

- Finance classifiers are English-heavy; validate any Chinese use on a labelled sample first.
- `ProsusAI/finbert` is non-commercial; `yiyanghkust/finbert-tone`,
  `ahmedrachid/FinancialBERT` and `nbroad/ESG-BERT` declare no licence.
- The catalog's chosen model for this capability is `Qwen4-35B-A3B`, a general LLM listed on the
  [text-generation candidates page](../text-generation/candidates.md).
- Entity and relation extraction is the separate capability `entity-relation-extraction`.
- A closed label set — alert severity, fault name, root-cause class, quality verdict — is
  this capability; a free-text explanation of the same event is `text-generation`.
- Log anomaly detection also appears on the
  [log anomaly page](../anomaly-detection/candidates.md); the
  classifier here is the label-producing part.
- `akashkuushwahaa/oncall-triage-qwen3-0.6b-GGUF` names ten faults from one demo application
  and returns `unknown` otherwise; it is a pattern, not a general model.
- `TextLayerAI/qwen3.5-0.8b-xbrl-tagging-lora` tags financial facts over a closed 139-concept
  set (FiNER-139), so it is a classifier, not free-text generation.
- `Dumi2025/log-anomaly-detection-model-new` and
  `mradermacher/llama-3.2-3b-sys-log-analysis-v1-GGUF` declare no licence field.
- No candidate was measured on this host or on the department's own alerts.
