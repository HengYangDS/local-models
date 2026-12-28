---
subject: local-models:research:text-generation:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-generation.md
---

# Quant-finance candidates for text generation (2026-12-26)

This page records the general LLM and finance-tuned LLM candidates of the `text-generation`
capability that the
[2026-12-26 quant-finance survey](../../scenarios/quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Parameter counts and licences come from the Hugging Face API read on 2026-12-25 and
2026-12-26; No model was measured for this page; weight estimates follow the [survey method](../../../governance/surveys.md).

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

## Notes

- Finance-tuned LLMs usually trail a same-size general model on general tasks, and many sit on
  older bases with weak long-context and tool-calling behaviour. Try a general model with RAG
  first and validate any finance model on the department's own labelled set.
- `Qwen4-35B-A3B` is the catalog's chosen model for text generation; `Qwen3.8-27B` is an
  alternative.
- Vision-language candidates are on the
  [visual-understanding candidates page](../visual-understanding/2026-12-26-quant-finance-candidates.md);
  code models are on the [code-completion candidates page](../code-completion/2026-12-26-quant-finance-candidates.md).
