---
subject: local-models:research:text-generation:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Text generation candidates

Candidates for the `text-generation` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs at the read dates the surveys name; the
shared method is the [survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

## General LLMs

| Model                           | Params              | Licence     | Tier position and weight estimate                                    | Quant use                        |
| ------------------------------- | ------------------- | ----------- | -------------------------------------------------------------------- | -------------------------------- |
| Qwen4-35B-A3B                   | 56.8B, 3B active    | Apache-2.0  | ≤32 at Q4 30.6 GiB; 32 to 64 at Q8 45.6 GiB                          | Q&A, extraction, document images |
| Qwen3.8-27B                     | 27.8B dense         | Apache-2.0  | ≤32 at Q4 18.1 GiB; 32 to 64 at BF16 50.1 GiB                        | research Q&A, long text          |
| GLM-4.7-Flash                   | 31.2B               | MIT         | ≤32 at Q4 17.1 GiB; 32 to 64 at BF16 55.8 GiB                        | text and tool calls              |
| gemma-4-31B-it                  | 31.3B               | Apache-2.0  | ≤32 at QAT Q4 16.4 GiB                                               | text and multimodal              |
| Qwen3.5-122B-A10B               | 125.1B, 10B active  | Apache-2.0  | 64 to 96 at Q4 71.7 GiB; Q5 85.6 GiB                                 | complex reasoning                |
| Nemotron-3.5-Super-VL-120B-A12B | 124.5B, 12B active  | OpenMDW-1.1 | 64 to 96 at Q4 67.1 GiB plus 1.6 GiB mmproj                          | long context, vision, documents  |
| Ling-3.2-air                    | 127.9B              | MIT         | 64 to 96 at Q4 about 73.8 GiB                                        | complex reasoning                |
| Step-3.7-Flash                  | 201.4B              | Apache-2.0  | 64 to 96 at IQ3_XXS 70.6 GiB                                         | complex reasoning, low bits      |
| gpt-oss-120b                    | 116.8B, 5.1B active | Apache-2.0  | 32 to 64 at MXFP4 59.0 GiB                                           | complex reasoning                |
| GLM-5.3-Flash                   | 321.3B              | MIT         | 64 to 96 only at 1 to 2 bit (86.7 to 101.3 GiB), high precision risk | low-bit only                     |

## Finance-tuned LLMs

| Model                          | Params     | Licence                                           | Tier position              | Note                                   |
| ------------------------------ | ---------- | ------------------------------------------------- | -------------------------- | -------------------------------------- |
| SUFE-AIFLM-Lab/Fin-R1          | 7.62B      | Apache-2.0 (card badge; API licence field empty)  | ≤32                        | finance reasoning on a Qwen2.5-7B base |
| TheFinAI/finma-7b-full         | 6.74B      | MIT (gated, terms)                                | ≤32                        | finance analysis                       |
| Duxiaoman-DI/XuanYuan-70B-Chat | 69.1B      | Llama 2 licence                                   | 32 to 64 at Q4 about 42 GB | Chinese finance chat                   |
| Duxiaoman-DI/XuanYuan-13B-Chat | 13.1B      | Llama 2 licence                                   | ≤32                        | Chinese finance chat                   |
| Duxiaoman-DI/XuanYuan-6B-Chat  | n/r        | Llama 2 licence                                   | ≤32                        | Chinese finance chat                   |
| FudanDISC/DISC-FinLLM          | 7B and 13B | code Apache-2.0; weights repository not reachable | ≤32                        | finance LLM suite                      |
| AI4Finance-Foundation/FinGPT   | varies     | framework MIT; weights vary by base               | varies                     | fine-tuning framework and weights      |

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

- Finance-tuned LLMs usually trail a same-size general model on general tasks, and many sit on
  older bases with weak long-context and tool-calling behaviour. Try a general model with RAG
  first and validate any finance model on the department's own labelled set.
- `Qwen4-35B-A3B` is the catalog's chosen model for text generation; `Qwen3.8-27B` is an
  alternative.
- Vision-language candidates are on the
  [visual-understanding candidates page](../visual-understanding/candidates.md);
  code models are on the [code-completion candidates page](../code-completion/candidates.md).
- Root-cause explanations are free text; when the output is one of a fixed label set the
  candidate belongs to `text-classification`.
- ISO 20022 and FHIR are standard message formats; the models are fine-tunes on those
  schemas. The FHIR model is a tool-call fine-tune. XBRL tagging is a closed-label classifier
  and sits on the operations classification page. No vendor weights for these standards were
  found in this scan.
- `siddharth797/gemma-RCA-GGUF`, `mradermacher/incident-commander-qwen3-1.7b-grpo-shaped-GGUF`
  and `sudhanshu/smollm2-noc-runbooks` declare no licence field.
- No candidate was measured on this host.
