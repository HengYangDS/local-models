---
subject: local-models:research:text-generation:2026-12-28-operations-and-standards-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Operations and standard-format candidates (2026-12-28)

This page records the incident-explanation and standard-format (ISO 20022, XBRL, FHIR)
candidates that the
[2026-12-28 data-department survey](../../scenarios/data-department/2026-12-28-platform-and-operations-model-survey.md)
names under `text-generation`. Parameter counts and licences come from the Hugging Face API read
on 2026-12-28. No model was downloaded or measured on this host; the tier follows the
[survey method](../../../governance/surveys.md).

## Incident, runbook and SRE candidates

| Model                                                       | Params | Licence    | Tier                  | Note                       |
| ----------------------------------------------------------- | ------ | ---------- | --------------------- | -------------------------- |
| anserinfo/root-cause-analyzer-long-desc-qwen2.5-7b-instruct | 7B     | Apache-2.0 | ≤32                   | root-cause explanation     |
| anserinfo/root-cause-analyzer-long                          | 7B     | Apache-2.0 | ≤32                   | same family                |
| siddharth797/gemma-RCA-GGUF                                 | n/r    | undeclared | ≤32                   | root-cause analysis        |
| mradermacher/incident-commander-qwen3-1.7b-grpo-shaped-GGUF | 1.7B   | undeclared | ≤32                   | incident commander         |
| sudhanshu/smollm2-noc-runbooks                              | n/r    | undeclared | ≤32                   | NOC runbooks; SmolLM2 base |
| mradermacher/gemma-4-E4B-it-SRE-GGUF                        | n/r    | Apache-2.0 | ≤32                   | SRE assistant              |
| aywengo/kafka-sre-gemma4-31b-gguf                           | 31B    | Apache-2.0 | ≤32 at Q4 about 19 GB | Kafka SRE                  |

## Security-operations candidates

| Model                                            | Params | Licence    | Tier                  | Note                         |
| ------------------------------------------------ | ------ | ---------- | --------------------- | ---------------------------- |
| SASVAAI/Gemma-4-26B-A4B-sigma-rules              | 25.81B | Apache-2.0 | ≤32 at Q4 about 15 GB | Sigma detection rules writer |
| HyperionGrayAI/cybermodels-soc-detection-siem-8b | 8B     | Apache-2.0 | ≤32                   | SOC detection; Qwen3-8B base |
| srandev/siem-triage-35b-th                       | 35.11B | Apache-2.0 | ≤32 at Q4 about 21 GB | SIEM triage                  |

## Standard-format candidates

| Model                                      | Params | Licence    | Tier position                                    | Note               |
| ------------------------------------------ | ------ | ---------- | ------------------------------------------------ | ------------------ |
| MichalGurin/Qwen2.5-14B-ISO20022           | 14.77B | Apache-2.0 | ≤32 at Q8 about 16 GB; 32–64 at BF16 about 33 GB | ISO 20022 messages |
| TextLayerAI/qwen3.5-0.8b-xbrl-tagging-lora | 0.8B   | Apache-2.0 | ≤32                                              | XBRL tagging LoRA  |
| metacareai/metacare-fhir-tools-qwen3-0.6b  | 0.60B  | Apache-2.0 | ≤32                                              | FHIR tool calls    |

## Notes

- Root-cause explanations are free text; when the output is one of a fixed label set the
  candidate belongs to `text-classification`.
- ISO 20022 and FHIR are standard message formats; the models are fine-tunes on those
  schemas. The FHIR model is a tool-call fine-tune. XBRL tagging is a closed-label classifier
  and sits on the operations classification page. No vendor weights for these standards were
  found in this scan.
- `siddharth797/gemma-RCA-GGUF`, `mradermacher/incident-commander-qwen3-1.7b-grpo-shaped-GGUF`
  and `sudhanshu/smollm2-noc-runbooks` declare no licence field.
- No candidate was measured on this host.
