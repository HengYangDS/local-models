---
subject: local-models:research:quant-finance:2026-12-26-quant-finance-model-survey
role: research
state: canonical
relations:
  informs:
    - ../../../reference/capabilities/README.md
    - ../../workstation/2026-12-18-local-model-survey-at-96gb.md
---

# Quant-finance models for one RTX 6000 Pro (2026-12-26)

This page surveys the open-weight model kinds a quant-finance department uses on one RTX 6000
Pro card with 96 GB of VRAM. The capability survey of
[2026-12-18](../../workstation/2026-12-18-local-model-survey-at-96gb.md) and the capability
reference pages cover the host's general jobs; this page gathers the finance-specific families
and the tools beside them into one scenario map: finance-tuned classifiers and LLMs, finance
embeddings, candlestick and time-series foundation models, tabular models, reinforcement-learning
and optimisation tools, factor mining, causal inference, benchmarks and guardrails. No new run
was made for this page: host figures are quoted from the capability reference pages and their
dated research, and everything else is published metadata or an estimate from the parameter
count.

Every model kind is mapped to the capability that names its effect. Every capability the
scenario map names keeps its candidate table under `docs/research/<capability>/`, and the
sections below link to it. Six kinds had no capability until this page; they are now `omitted` entries in
`catalog/capabilities.toml`: entity and relation extraction, anomaly and drift detection,
symbolic regression, causal inference, policy learning and PII redaction. Fine-tuning bases,
training libraries, optimisation solvers and benchmarks are not capabilities; the map says so,
and they stay in the sections or capability pages that name them.

## Scope and method

- **Target.** One RTX 6000 Pro (96 GB, Blackwell) with three weight tiers: at most 32 GB, 32 to
  64 GB, and 64 to 96 GB. This Mac's unified memory is not discussed.
- **Inclusion.** Open-weight models and open-source libraries usable in a quant-finance workflow.
  Closed models, hosted APIs, and the unrelated media kinds (image, video, music, 3D,
  computer-use) are left out.
- **Sources.** Licence, safetensors parameter total, creation date and gating flag come from the
  Hugging Face API, read on 2026-12-25 and 2026-12-26. Library licences come from the GitHub API
  on 2026-12-26. `other` is what the API reports for a custom licence the card must be read for;
  `undeclared` means the card has no licence field, so all rights stay with the author.
- **Tier positions.** Estimated from the parameter count: BF16 about 2.2 GB per 1B parameters
  with 10 % overhead, FP8 or Q8 about 1.1, Q4 about 0.6. These are weights only; KV cache,
  activations and framework overhead come on top. Nothing was measured on an RTX 6000 Pro.
- **Limits.** A model the searches did not return is not covered. A parameter count marked "~"
  comes from the card rather than the safetensors header; "n/r" means the API reported none and
  the card gives no figure.

## Scenario map

| Scenario                  | Model kinds                                                                                                                                 | Capabilities                                                                                   | Section     |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- | ----------- |
| Data production           | document OCR, layout and table parsing; speech recognition; speech understanding; translation; speech synthesis                             | `document-ocr`, `speech-recognition`, `audio-understanding`, `translation`, `speech-synthesis` | A1 to A5    |
| Text signals (System 1)   | finance sentiment and classification; entity and relation extraction                                                                        | `text-classification`, `entity-relation-extraction`                                            | B1 to B2    |
| Retrieval and RAG         | text and vision embeddings; rerankers; code retrieval                                                                                       | `text-embedding`, `multimodal-embedding`, `reranking`, `code-retrieval`                        | C1 to C2    |
| Research and generation   | general LLMs and vision-language models; finance-tuned LLMs                                                                                 | `text-generation`, `visual-understanding`                                                      | D1 to D2    |
| Prediction                | time-series foundation models; candlestick model; deep forecasting libraries; tabular models and boosted trees; anomaly and drift detection | `time-series-forecasting`, `tabular-prediction`, `anomaly-detection`                           | E, F1 to F2 |
| Decision and optimisation | reinforcement-learning trading frameworks; offline RL; optimisation solvers                                                                 | `policy-learning`                                                                              | G1 to G2    |
| Factors and causality     | symbolic regression and alpha mining; causal inference                                                                                      | `symbolic-regression`, `causal-inference`                                                      | H1 to H2    |
| Development support       | code models; fine-tuning bases                                                                                                              | `code-completion`; fine-tuning bases: training input, not a capability                         | I           |
| Compliance and safety     | guardrails; PII filters                                                                                                                     | `safety-filtering`, `pii-redaction`                                                            | J           |
| Evaluation                | finance benchmarks                                                                                                                          | none: evaluation data, not a model effect                                                      | K           |

Deep forecasting libraries (E), optimisation solvers (G2) and benchmarks (K) are not
capabilities: the catalog names jobs a local model does. The deep forecasting libraries sit on
the time-series-forecasting candidates page; solvers and benchmarks stay in this page.

## A. Data production

### A1. Document OCR, layout and table parsing

Capability `document-ocr` (chosen): its seven candidates are on
[the capability's candidates page](../../capabilities/document-ocr/2026-12-26-quant-finance-candidates.md).

### A2. Speech recognition

Capability `speech-recognition` (chosen): its nine candidate rows are on
[the capability's candidates page](../../capabilities/speech-recognition/2026-12-26-quant-finance-candidates.md).
The streaming row is the streaming model of the separate capability
`streaming-speech-recognition` (untested) and stays on the same page.

### A3. Speech understanding

Capability `audio-understanding` (chosen): its candidate is on
[the capability's candidates page](../../capabilities/audio-understanding/2026-12-26-quant-finance-candidates.md).

### A4. Translation

Capability `translation` (omitted): its five candidates are on
[the capability's candidates page](../../capabilities/translation/2026-12-26-quant-finance-candidates.md).

### A5. Speech synthesis

Capability `speech-synthesis` (chosen): its candidate is on
[the capability's candidates page](../../capabilities/speech-synthesis/2026-12-26-quant-finance-candidates.md).

## B. Text signals (System 1)

### B1. Finance sentiment and classification

Capability `text-classification` (chosen): its seven finance-classifier candidates are on
[the capability's candidates page](../../capabilities/text-classification/2026-12-26-quant-finance-candidates.md).

### B2. Entity and relation extraction

Capability `entity-relation-extraction` (omitted): its two candidates are on
[the capability's candidates page](../../capabilities/entity-relation-extraction/2026-12-26-quant-finance-candidates.md).

## C. Retrieval and RAG

### C1. Embeddings

Capability `text-embedding` (chosen): its ten text candidates are on
[the capability's candidates page](../../capabilities/text-embedding/2026-12-26-quant-finance-candidates.md).
Capability `multimodal-embedding` (chosen): its two candidates are on
[the capability's candidates page](../../capabilities/multimodal-embedding/2026-12-26-quant-finance-candidates.md).
Capability `code-retrieval` (chosen): its candidate is on
[the capability's candidates page](../../capabilities/code-retrieval/2026-12-26-quant-finance-candidates.md).

### C2. Rerankers

Capability `reranking` (chosen): its nine candidates are on
[the capability's candidates page](../../capabilities/reranking/2026-12-26-quant-finance-candidates.md).

## D. Research and generation (System 2)

### D1. General LLMs and vision-language models

Capability `text-generation` (chosen): its ten general LLM candidates are on
[the capability's candidates page](../../capabilities/text-generation/2026-12-26-quant-finance-candidates.md).
Capability `visual-understanding` (chosen): its three vision-language candidates are on
[the capability's candidates page](../../capabilities/visual-understanding/2026-12-26-quant-finance-candidates.md).

### D2. Finance-tuned LLMs

Capability `text-generation` (chosen): its seven finance-tuned LLM candidates are on
[the capability's candidates page](../../capabilities/text-generation/2026-12-26-quant-finance-candidates.md).

## E. Prediction: time series

### E1. Time-series foundation models, candlestick model and deep forecasting libraries

Capability `time-series-forecasting` (omitted): its 13 foundation models, the four Kronos
candlestick models and the eight deep forecasting libraries (training code, not a capability)
are on
[the capability's candidates page](../../capabilities/time-series-forecasting/2026-12-26-quant-finance-candidates.md).

## F. Prediction: tabular models and anomalies

### F1. Tabular foundation models and boosted trees

Capability `tabular-prediction` (omitted): its three foundation models and the boosted-tree
libraries are on
[the capability's candidates page](../../capabilities/tabular-prediction/2026-12-26-quant-finance-candidates.md).

### F2. Anomaly and drift detection

Capability `anomaly-detection` (omitted): its two candidate libraries are on
[the capability's candidates page](../../capabilities/anomaly-detection/2026-12-26-quant-finance-candidates.md).
The adversarial-detection part of `alibi-detect` belongs to compliance and safety
(`safety-filtering`), not this capability.

## G. Decision and optimisation

### G1. Reinforcement-learning trading frameworks and offline RL

Capability `policy-learning` (omitted): its six candidate frameworks are on
[the capability's candidates page](../../capabilities/policy-learning/2026-12-26-quant-finance-candidates.md).

### G2. Optimisation solvers

| Project         | Licence    | Note                                                   |
| --------------- | ---------- | ------------------------------------------------------ |
| cvxpy/cvxpy     | Apache-2.0 | convex optimisation for portfolio construction         |
| google/or-tools | Apache-2.0 | combinatorial optimisation (scheduling and allocation) |

These are deterministic solvers, not a model capability: no catalog entry names them.

## H. Factors and causality

### H1. Symbolic regression and alpha mining

Capability `symbolic-regression` (omitted): its four candidate projects are on
[the capability's candidates page](../../capabilities/symbolic-regression/2026-12-26-quant-finance-candidates.md).
`AlphaGPT` and `alphagen` train with reinforcement learning; they are listed there for the
formula they produce, and the training side belongs to `policy-learning`.

### H2. Causal inference

Capability `causal-inference` (omitted): its three candidate libraries are on
[the capability's candidates page](../../capabilities/causal-inference/2026-12-26-quant-finance-candidates.md).

## I. Development support: code models and fine-tuning bases

Capability `code-completion` (omitted): its three code-model candidates are on
[the capability's candidates page](../../capabilities/code-completion/2026-12-26-quant-finance-candidates.md).
Capability `code-retrieval` (chosen): its candidate is on
[the capability's candidates page](../../capabilities/code-retrieval/2026-12-26-quant-finance-candidates.md).
Fine-tuning bases are training input, not a model capability, and are listed here rather
than under text signals.

### Fine-tuning bases (training input, not a capability)

| Model                            | Params | Licence                   | Tier | Note |
| -------------------------------- | ------ | ------------------------- | ---- | ---- |
| Qwen/Qwen3-0.6B                  | 0.75B  | Apache-2.0                | ≤32  |      |
| Qwen/Qwen3-4B                    | 4.02B  | Apache-2.0                | ≤32  |      |
| meta-llama/Llama-3.2-3B-Instruct | 3.21B  | Llama 3.2 licence (gated) | ≤32  |      |
| google/gemma-3-4b-it             | 4.30B  | Gemma Terms (gated)       | ≤32  |      |

The 2026-12-18 survey retires a 2025 model when a newer release supersedes it; the four bases
above are the ones the quant-finance survey names, and none is from the 2026 generation.

## J. Compliance and safety

Capability `safety-filtering` (omitted): its five guardrail models are on
[the capability's candidates page](../../capabilities/safety-filtering/2026-12-26-quant-finance-candidates.md).
PII redaction is the separate capability `pii-redaction` (omitted); its candidate
`openai/privacy-filter` is on
[the capability's candidates page](../../capabilities/pii-redaction/2026-12-26-quant-finance-candidates.md).

## K. Evaluation benchmarks

| Dataset                                                            | Licence             | Note                                      |
| ------------------------------------------------------------------ | ------------------- | ----------------------------------------- |
| FinanceBench (PatronusAI/financebench)                             | CC-BY-NC-4.0        | financial question answering over filings |
| FinEval (SUFE-AIFLM-Lab/FinEval)                                   | CC-BY-NC-SA-4.0     | Chinese finance benchmark                 |
| FinQA (ibm-research/finqa)                                         | CC-BY-4.0           | numerical question answering over reports |
| TAT-QA (next-tat/TAT-QA)                                           | CC-BY-4.0           | table-and-text question answering         |
| FinanceMTEB datasets (FinanceMTEB/FinanceBench, FinanceMTEB/TATQA) | licence not checked | retrieval embedding benchmark             |

FinanceMTEB measures retrieval embeddings (`text-embedding`); the other four measure question
answering over filings and reports, or Chinese finance knowledge (FinEval). Benchmark scores
are publisher or third-party results, not host measurements. Validate on the department's own
labelled samples, especially for Chinese data.

## L. Licence red lines

| Category       | Licences                                                                                                          | Examples                                                                                                                               |
| -------------- | ----------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Commercial use | Apache-2.0, MIT, BSD-3-Clause, OpenMDW, CC-BY-4.0 (attribution)                                                   | Qwen series, GLM, gemma-4, Ling, Qwen3-Embedding, GLM-OCR, Chronos-3, TabICL v2, Qwen3-Coder, Kronos, Sundial, Toto                    |
| Conditional    | Qwen licence, Llama 2/3/4 licences, Gemma Terms, DeepSeek licence, CC-BY-SA-4.0, Apache-2.0 with additional terms | Qwen2.5-VL-72B, XuanYuan, TranslateGemma, DeepSeek-Coder-V2-Lite, sec-bert-base, MinerU, ShieldGemma                                   |
| Non-commercial | CC-BY-NC family, TimesFM licence, TabPFN licence, jina non-commercial                                             | FinBERT, mREBEL, jina-reranker-v3.5, TimesFM 3.0, moirai, TabPFN 3.5, NLLB-200, finance-embeddings-investopedia, FinanceBench, FinEval |
| Undeclared     | no licence field; all rights reserved                                                                             | finbert-tone, FinancialBERT, ESG-BERT, ICT-FinD-Lab/alphagen                                                                           |
| Read the card  | `other` from the API                                                                                              | Timestral, EconML, CausalML, ElegantRL, alibi-detect, Llama-Guard-4, nemotron-3.5-asr-streaming                                        |

External deliverables use only the commercial-use row. The conditional row needs the full text
read and its conditions met. Non-commercial and undeclared models stay in internal research
until replaced.

## M. Memory tiers and resident sets

| Tier          | What fits                                                                               | Business meaning                                                                  |
| ------------- | --------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| at most 32 GB | all System 1 models, plus one Q4 27 to 35B general model                                | batch data production, light Q&A, signal computation                              |
| 32 to 64 GB   | Q8 or BF16 of a 27 to 35B model, or Q4 of a 70B vision model, or Q4 of a 35B code model | long-context research, concurrent RAG, higher-quality code                        |
| 64 to 96 GB   | a 120B-class mixture-of-experts model at 4-bit                                          | the strongest single-card System 2 reasoning; the rest goes to KV and concurrency |

| Precision        | GB per 1B parameters, weights with 10 % overhead |
| ---------------- | ------------------------------------------------ |
| BF16             | about 2.2                                        |
| FP8 or Q8        | about 1.1                                        |
| Q4, MXFP4, NVFP4 | about 0.6                                        |

- **Weights.** A mixture-of-experts model takes memory by its total parameters and runs by its
  active parameters.
- **Context.** The KV cache grows with context and concurrency; a dense 70B-class model needs
  about 10 GB at 32K context. KV quantisation can halve that or more.
- **Spill.** 96 GB is VRAM, not system memory. Spill to system memory goes over PCIe and slows
  sharply.
- **Concurrency.** Research, batch data production and moderate serving fit; high-concurrency
  online trading decisions do not.

Three workload sets:

- **Data production:** the System 1 model group resident, plus one Q4 27 to 35B model for
  extraction and cleaning, writing a structured store.
- **Research Q&A:** one System 2 model resident, plus embedding, reranking and OCR, answering
  report and filing questions through RAG.
- **Quant research:** time-series and tabular models, the code model and policy training take
  turns, switched per task.

## N. Excluded and unproved

- Excluded: image generation and editing, video generation, music, 3D, voice cloning and
  computer-use; closed models and hosted APIs; this Mac's unified memory; large-scale
  pretraining.
- Not measured: every memory figure is an estimate from the parameter count; no RTX 6000 Pro
  run exists.
- Not measured: finance small models and finance-tuned LLMs on Chinese data; validate on the
  department's own labelled samples first.
- Not verified: the licence of MinerU2.5-Pro weights (repository gated), the FinanceMTEB
  datasets, the `other` licences (Timestral, EconML, CausalML, ElegantRL, alibi-detect,
  Llama-Guard-4, nemotron-3.5-asr-streaming), and the `undeclared` ones (finbert-tone, FinancialBERT,
  ESG-BERT, alphagen).
- Not covered: a model the searches did not return; publisher benchmark results are not quoted
  here as host evidence.

## Related pages

- [Local model survey at 96 GB (2026-12-18)](../../workstation/2026-12-18-local-model-survey-at-96gb.md)
- Capability candidates for the kinds this page added:
  [entity and relation extraction](../../capabilities/entity-relation-extraction/2026-12-26-quant-finance-candidates.md),
  [anomaly and drift detection](../../capabilities/anomaly-detection/2026-12-26-quant-finance-candidates.md),
  [symbolic regression](../../capabilities/symbolic-regression/2026-12-26-quant-finance-candidates.md),
  [causal inference](../../capabilities/causal-inference/2026-12-26-quant-finance-candidates.md),
  [policy learning](../../capabilities/policy-learning/2026-12-26-quant-finance-candidates.md),
  [PII redaction](../../capabilities/pii-redaction/2026-12-26-quant-finance-candidates.md)
- Capability references: [document-ocr](../../../reference/capabilities/document-ocr.md),
  [text-classification](../../../reference/capabilities/text-classification.md),
  [speech-recognition](../../../reference/capabilities/speech-recognition.md),
  [speech-synthesis](../../../reference/capabilities/speech-synthesis.md),
  [audio-understanding](../../../reference/capabilities/audio-understanding.md),
  [text-embedding](../../../reference/capabilities/text-embedding.md),
  [reranking](../../../reference/capabilities/reranking.md),
  [code-retrieval](../../../reference/capabilities/code-retrieval.md),
  [text-generation](../../../reference/capabilities/text-generation.md),
  [visual-understanding](../../../reference/capabilities/visual-understanding.md)
- [System One decision models, intent routing and urgency (2026-12-09)](../../capabilities/text-classification/2026-12-09-decision-models-and-intent.md)
