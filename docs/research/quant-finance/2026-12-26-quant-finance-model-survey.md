---
subject: local-models:research:quant-finance:2026-12-26-quant-finance-model-survey
role: research
state: canonical
relations:
  informs:
    - ../../reference/capabilities/README.md
    - ../workstation/2026-12-18-local-model-survey-at-96gb.md
---

# Quant-finance models for one RTX 6000 Pro (2026-12-26)

This page surveys the open-weight model kinds a quant-finance department uses on one RTX 6000
Pro card with 96 GB of VRAM. The capability survey of
[2026-12-18](../workstation/2026-12-18-local-model-survey-at-96gb.md) and the capability
reference pages cover the host's general jobs; this page gathers the finance-specific families
and the tools beside them into one scenario map: finance-tuned classifiers and LLMs, finance
embeddings, candlestick and time-series foundation models, tabular models, reinforcement-learning
and optimisation tools, factor mining, causal inference, benchmarks and guardrails. No new run
was made for this page: host figures are quoted from the capability reference pages and their
dated research, and everything else is published metadata or an estimate from the parameter
count.

Every model kind is mapped to the capability that names its effect. Six kinds had no capability
until this page; they are now `omitted` entries in `catalog/capabilities.toml`, and their
candidate tables live under `docs/research/<capability>/` rather than here: entity and relation
extraction, anomaly and drift detection, symbolic regression, causal inference, policy learning
and PII redaction. Fine-tuning bases, training libraries, optimisation solvers and benchmarks
are not capabilities; the map says so, and they stay in this page.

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

| Scenario                  | Model kinds                                                                                                                                 | Capabilities                                                                                   | Section            |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- | ------------------ |
| Data production           | document OCR, layout and table parsing; speech recognition; speech understanding; translation; speech synthesis                             | `document-ocr`, `speech-recognition`, `audio-understanding`, `translation`, `speech-synthesis` | A1 to A5           |
| Text signals (System 1)   | finance sentiment and classification; entity and relation extraction                                                                        | `text-classification`, `entity-relation-extraction`                                            | B1 to B2           |
| Retrieval and RAG         | text and vision embeddings; rerankers; code retrieval                                                                                       | `text-embedding`, `multimodal-embedding`, `reranking`, `code-retrieval`                        | C1 to C2           |
| Research and generation   | general LLMs and vision-language models; finance-tuned LLMs                                                                                 | `text-generation`, `visual-understanding`                                                      | D1 to D2           |
| Prediction                | time-series foundation models; candlestick model; deep forecasting libraries; tabular models and boosted trees; anomaly and drift detection | `time-series-forecasting`, `tabular-prediction`, `anomaly-detection`                           | E1 to E3, F1 to F2 |
| Decision and optimisation | reinforcement-learning trading frameworks; offline RL; optimisation solvers                                                                 | `policy-learning`                                                                              | G1 to G2           |
| Factors and causality     | symbolic regression and alpha mining; causal inference                                                                                      | `symbolic-regression`, `causal-inference`                                                      | H1 to H2           |
| Development support       | code models; fine-tuning bases                                                                                                              | `text-generation`, `code-completion`                                                           | I                  |
| Compliance and safety     | guardrails; PII filters                                                                                                                     | `safety-filtering`, `pii-redaction`                                                            | J                  |
| Evaluation                | finance benchmarks                                                                                                                          | none: evaluation data, not a model effect                                                      | K                  |

Deep forecasting libraries (E3), optimisation solvers (G2) and benchmarks (K) are not
capabilities: the catalog names jobs a local model does. Registries, solvers and datasets stay
in this page.

## A. Data production

### A1. Document OCR, layout and table parsing

| Model                             | Params | Licence                                                     | Tier | Note                                                                                                |
| --------------------------------- | ------ | ----------------------------------------------------------- | ---- | --------------------------------------------------------------------------------------------------- |
| zai-org/GLM-OCR                   | 1.3B   | MIT                                                         | ≤32  | chosen; measured (document-ocr reference)                                                           |
| deepseek-ai/DeepSeek-OCR-2        | 3.4B   | Apache-2.0                                                  | ≤32  | structured document OCR                                                                             |
| PaddlePaddle/PaddleOCR-VL-1.8     | 0.96B  | Apache-2.0                                                  | ≤32  | OCR and layout; the 1.0B PaddleOCR-VL is the earlier model                                          |
| ibm-granite/granite-docling-v2-2b | 2.7B   | Apache-2.0                                                  | ≤32  | document to structured output                                                                       |
| rednote-hilab/dots.ocr            | 3.0B   | MIT                                                         | ≤32  | document OCR                                                                                        |
| PaddlePaddle/PP-DocLayoutV3       | n/r    | Apache-2.0                                                  | ≤32  | layout analysis                                                                                     |
| opendatalab/MinerU2.5-Pro         | n/r    | code Apache-2.0 plus additional terms; weights not verified | n/r  | PDF to Markdown and tables; a commercial licence is needed above 100M MAU or US$20M monthly revenue |

Research reports are the weak spot of OCR: tables and dense layouts need a spot check on the
department's own samples. A1 owns extraction of a document to structured text; the
vision-language models of D1 read charts, tables and layouts when reasoning over the document is
needed.

### A2. Speech recognition

| Model                                  | Params | Licence             | Tier | Note                                                           |
| -------------------------------------- | ------ | ------------------- | ---- | -------------------------------------------------------------- |
| Qwen/Qwen3-ASR-1.7B                    | 2.35B  | Apache-2.0          | ≤32  | chosen; measured (speech-recognition reference)                |
| Qwen/Qwen3-ASR-0.6B                    | 0.94B  | Apache-2.0          | ≤32  | smaller sibling                                                |
| microsoft/VibeVoice-ASR                | 8.67B  | MIT                 | ≤32  | long audio with speakers; BF16 about 19 GB                     |
| CohereLabs/cohere-transcribe-2.0       | 2.15B  | Apache-2.0          | ≤32  | multilingual transcription                                     |
| openai/whisper-large-v3-turbo          | 0.81B  | MIT                 | ≤32  | transcription and English translation                          |
| FunAudioLLM/Fun-ASR-Nano-2512          | ~0.8B  | Apache-2.0          | ≤32  | lightweight                                                    |
| nvidia/nemotron-3.5-asr-streaming-0.6b | 0.64B  | other (OpenMDW-1.1) | ≤32  | streaming; the card names OpenMDW-1.1, the API reports `other` |
| nvidia/parakeet-tdt-0.6b-v3            | 0.63B  | CC-BY-4.0           | ≤32  | English                                                        |
| nvidia/canary-qwen-2.5b                | 2.56B  | CC-BY-4.0           | ≤32  | English                                                        |

These serve earnings-call, roadshow and phone recordings.

### A3. Speech understanding

| Model                   | Params | Licence    | Tier | Note                                                                                                  |
| ----------------------- | ------ | ---------- | ---- | ----------------------------------------------------------------------------------------------------- |
| Qwen2-Audio-7B-Instruct | 8.4B   | Apache-2.0 | ≤32  | chosen as audio-understanding; measured (audio-understanding reference); tone and paralinguistic cues |

### A4. Translation

| Model                            | Params | Licence             | Tier | Note            |
| -------------------------------- | ------ | ------------------- | ---- | --------------- |
| tencent/Hy-MT3-7B                | 7.5B   | Apache-2.0          | ≤32  | multilingual    |
| IndexTeam/Index-Translate-9B     | 9.65B  | Apache-2.0          | ≤32  | multilingual    |
| IndexTeam/Index-Translate-2B     | 2.27B  | Apache-2.0          | ≤32  | smaller sibling |
| google/translategemma-4b-it      | 4.3B   | Gemma Terms (gated) | ≤32  | multilingual    |
| facebook/nllb-200-distilled-600M | ~0.6B  | CC-BY-NC-4.0        | ≤32  | non-commercial  |

### A5. Speech synthesis

| Model                                                        | Params                                      | Licence    | Tier | Note                                                                      |
| ------------------------------------------------------------ | ------------------------------------------- | ---------- | ---- | ------------------------------------------------------------------------- |
| Qwen3-TTS-1.7B (mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16) | 1.93B (MLX repo; the model is the 1.7B one) | Apache-2.0 | ≤32  | chosen; measured (speech-synthesis reference); synthesised test data only |

Synthetic audio must be labelled as generated.

## B. Text signals (System 1)

### B1. Finance sentiment and classification

| Model                             | Params | Licence         | Tier | Note                                             |
| --------------------------------- | ------ | --------------- | ---- | ------------------------------------------------ |
| ProsusAI/finbert                  | 0.11B  | CC-BY-NC-SA-4.0 | ≤32  | English financial-news sentiment; non-commercial |
| yiyanghkust/finbert-tone          | n/r    | undeclared      | ≤32  | English tone; the card gives no size             |
| yiyanghkust/finbert-tone-chinese  | 0.10B  | Apache-2.0      | ≤32  | Chinese tone                                     |
| bardsai/finance-sentiment-zh-base | 0.10B  | Apache-2.0      | ≤32  | Chinese sentiment                                |
| ahmedrachid/FinancialBERT         | n/r    | undeclared      | ≤32  | English sentiment; the card gives no size        |
| nlpaueb/sec-bert-base             | ~0.11B | CC-BY-SA-4.0    | ≤32  | US SEC filing classification                     |
| nbroad/ESG-BERT                   | 0.11B  | undeclared      | ≤32  | ESG topic classification                         |

### B2. Entity and relation extraction

Capability `entity-relation-extraction` (omitted): its two candidates are on
[the capability's candidates page](../entity-relation-extraction/2026-12-26-quant-finance-candidates.md).

Finance classifiers are English-heavy; validate any Chinese use on a labelled sample first.

## C. Retrieval and RAG

### C1. Embeddings

| Model                                           | Params | Licence      | Tier | Note                                              |
| ----------------------------------------------- | ------ | ------------ | ---- | ------------------------------------------------- |
| Qwen/Qwen3-Embedding-0.6B                       | 0.60B  | Apache-2.0   | ≤32  | about 1.3 GB BF16                                 |
| Qwen/Qwen3-Embedding-4B                         | 4.02B  | Apache-2.0   | ≤32  | about 8.8 GB                                      |
| Qwen/Qwen3-Embedding-8B                         | 7.57B  | Apache-2.0   | ≤32  | about 16.7 GB; chosen (text-embedding reference)  |
| Qwen/Qwen3-VL-Embedding-2B                      | 2.13B  | Apache-2.0   | ≤32  | text and image                                    |
| Qwen/Qwen3-VL-Embedding-8B                      | 8.14B  | Apache-2.0   | ≤32  | text and image                                    |
| BAAI/bge-m3                                     | ~0.6B  | MIT          | ≤32  | dense, sparse and multi-vector retrieval          |
| intfloat/multilingual-e5-large                  | 0.56B  | MIT          | ≤32  | multilingual                                      |
| google/embeddinggemma-2                         | 0.74B  | Apache-2.0   | ≤32  | lightweight                                       |
| Snowflake/snowflake-arctic-embed-l-v2.0         | 0.57B  | Apache-2.0   | ≤32  | multilingual                                      |
| Alibaba-NLP/gte-multilingual-base               | 0.31B  | Apache-2.0   | ≤32  | multilingual                                      |
| ibm-granite/granite-embedding-278m-multilingual | 0.28B  | Apache-2.0   | ≤32  | lightweight                                       |
| FinLang/finance-embeddings-investopedia         | 0.11B  | CC-BY-NC-4.0 | ≤32  | finance-domain embedding; non-commercial          |
| minishlab/blink-code-16M                        | 16M    | MIT          | CPU  | code retrieval; chosen (code-retrieval reference) |

### C2. Rerankers

| Model                                      | Params | Licence      | Tier | Note                                          |
| ------------------------------------------ | ------ | ------------ | ---- | --------------------------------------------- |
| Qwen/Qwen3-Reranker-0.6B                   | 0.60B  | Apache-2.0   | ≤32  |                                               |
| Qwen/Qwen3-Reranker-4B                     | 4.02B  | Apache-2.0   | ≤32  |                                               |
| Qwen/Qwen3-Reranker-8B                     | 8.19B  | Apache-2.0   | ≤32  |                                               |
| Qwen/Qwen3-VL-Reranker-2B                  | 2.13B  | Apache-2.0   | ≤32  | text and image                                |
| Qwen/Qwen3-VL-Reranker-8B                  | 8.77B  | Apache-2.0   | ≤32  | text and image                                |
| BAAI/bge-reranker-v2-m3                    | 0.57B  | Apache-2.0   | ≤32  |                                               |
| Alibaba-NLP/gte-multilingual-reranker-base | 0.31B  | Apache-2.0   | ≤32  |                                               |
| mixedbread-ai/mxbai-rerank-large-v2        | 1.54B  | Apache-2.0   | ≤32  |                                               |
| jinaai/jina-reranker-v3.5                  | 0.60B  | CC-BY-NC-4.0 | ≤32  | non-commercial; the catalog's chosen reranker |

For external deliverables prefer the Apache-2.0 rerankers over jina's non-commercial licence.

## D. Research and generation (System 2)

### D1. General LLMs and vision-language models

| Model                           | Params              | Licence      | Tier position and weight estimate                                    | Quant use                                     |
| ------------------------------- | ------------------- | ------------ | -------------------------------------------------------------------- | --------------------------------------------- |
| Qwen4-35B-A3B                   | 56.8B, 3B active    | Apache-2.0   | ≤32 at Q4 30.6 GiB; 32 to 64 at Q8 45.6 GiB                          | Q&A, extraction, document images              |
| Qwen3.8-27B                     | 27.8B dense         | Apache-2.0   | ≤32 at Q4 18.1 GiB; 32 to 64 at BF16 50.1 GiB                        | research Q&A, long text                       |
| GLM-4.7-Flash                   | 31.2B               | MIT          | ≤32 at Q4 17.1 GiB; 32 to 64 at BF16 55.8 GiB                        | text and tool calls                           |
| gemma-4-31B-it                  | 31.3B               | Apache-2.0   | ≤32 at QAT Q4 16.4 GiB                                               | text and multimodal                           |
| Qwen3.5-122B-A10B               | 125.1B, 10B active  | Apache-2.0   | 64 to 96 at Q4 71.7 GiB; Q5 85.6 GiB                                 | complex reasoning                             |
| Nemotron-3.5-Super-VL-120B-A12B | 124.5B, 12B active  | OpenMDW-1.1  | 64 to 96 at Q4 67.1 GiB plus 1.6 GiB mmproj                          | long context, vision, documents               |
| Ling-3.2-air                    | 127.9B              | MIT          | 64 to 96 at Q4 about 73.8 GiB                                        | complex reasoning                             |
| Step-3.7-Flash                  | 201.4B              | Apache-2.0   | 64 to 96 at IQ3_XXS 70.6 GiB                                         | complex reasoning, low bits                   |
| gpt-oss-120b                    | 116.8B, 5.1B active | Apache-2.0   | 32 to 64 at MXFP4 59.0 GiB                                           | complex reasoning                             |
| Qwen3-VL-32B-Instruct           | 33.4B dense         | Apache-2.0   | ≤32 at Q4 18.4 GiB; 32 to 64 at Q8 32.4 GiB                          | report charts, candlestick charts, PDF layout |
| Qwen3-VL-30B-A3B-Instruct       | 31.1B, 3B active    | Apache-2.0   | ≤32 at Q4 about 18 GB                                                | charts and documents                          |
| Qwen2.5-VL-72B-Instruct         | 72B dense           | Qwen licence | 32 to 64 at Q4 about 44 to 50 GB                                     | high-accuracy charts and documents            |
| GLM-5.3-Flash                   | 321.3B              | MIT          | 64 to 96 only at 1 to 2 bit (86.7 to 101.3 GiB), high precision risk | low-bit only                                  |

### D2. Finance-tuned LLMs

| Model                          | Params     | Licence                                           | Tier position              | Note                                   |
| ------------------------------ | ---------- | ------------------------------------------------- | -------------------------- | -------------------------------------- |
| SUFE-AIFLM-Lab/Fin-R1          | 7.62B      | Apache-2.0 (card badge; API licence field empty)  | ≤32                        | finance reasoning on a Qwen2.5-7B base |
| TheFinAI/finma-7b-full         | 6.74B      | MIT (gated, terms)                                | ≤32                        | finance analysis                       |
| Duxiaoman-DI/XuanYuan-70B-Chat | 69.1B      | Llama 2 licence                                   | 32 to 64 at Q4 about 42 GB | Chinese finance chat                   |
| Duxiaoman-DI/XuanYuan-13B-Chat | 13.1B      | Llama 2 licence                                   | ≤32                        | Chinese finance chat                   |
| Duxiaoman-DI/XuanYuan-6B-Chat  | n/r        | Llama 2 licence                                   | ≤32                        | Chinese finance chat                   |
| FudanDISC/DISC-FinLLM          | 7B and 13B | code Apache-2.0; weights repository not reachable | ≤32                        | finance LLM suite                      |
| AI4Finance-Foundation/FinGPT   | varies     | framework MIT; weights vary by base               | varies                     | fine-tuning framework and weights      |

Finance-tuned LLMs usually trail a same-size general model on general tasks, and many sit on
older bases with weak long-context and tool-calling behaviour. Try a general model with RAG
first and validate any finance model on the department's own labelled set.

## E. Prediction: time series

### E1. Time-series foundation models

| Model                                         | Params | Licence                                | Tier | Note                    |
| --------------------------------------------- | ------ | -------------------------------------- | ---- | ----------------------- |
| amazon/chronos-3                              | 0.47B  | Apache-2.0                             | ≤32  | probabilistic zero-shot |
| amazon/chronos-bolt-base                      | 0.21B  | Apache-2.0                             | ≤32  |                         |
| google/timesfm-2.5-200m-pytorch               | 0.23B  | Apache-2.0                             | ≤32  |                         |
| google/timesfm-3.0-pytorch                    | 0.33B  | other (TimesFM non-commercial licence) | ≤32  | internal research only  |
| ibm-granite/granite-timeseries-patchtst-fm-r2 | 0.38B  | OpenMDW-1.0                            | ≤32  |                         |
| ibm-granite/granite-timeseries-ttm-r3         | 1.4M   | Apache-2.0                             | ≤32  |                         |
| mistralai/Timestral-209M                      | 0.21B  | other (modified MIT per card)          | ≤32  |                         |
| thuml/sundial-base-128m                       | 0.13B  | Apache-2.0                             | ≤32  |                         |
| Datadog/Toto-Open-Base-1.0                    | 0.15B  | Apache-2.0                             | ≤32  |                         |
| AutonLab/MOMENT-1-large                       | 0.35B  | MIT                                    | ≤32  |                         |
| time-series-foundation-models/Lag-Llama       | 2.4M   | Apache-2.0                             | ≤32  |                         |
| salesforce/moirai-2.0-R-small                 | 11M    | CC-BY-NC-4.0                           | ≤32  | non-commercial          |
| salesforce/moirai-1.1-R-base                  | 91M    | CC-BY-NC-4.0                           | ≤32  | non-commercial          |

All of E1 fit the 32 GB tier. They output probability distributions for volatility, volume and
macro series; they do not replace econometric models, and any use needs out-of-sample
validation.

### E2. Financial candlestick model

| Model                           | Params | Licence | Tier | Note                                     |
| ------------------------------- | ------ | ------- | ---- | ---------------------------------------- |
| NeoQuasar/Kronos-base           | 102M   | MIT     | ≤32  | K-line (OHLCV) sequence foundation model |
| NeoQuasar/Kronos-small          | 24.7M  | MIT     | ≤32  |                                          |
| NeoQuasar/Kronos-mini           | 4.1M   | MIT     | ≤32  |                                          |
| NeoQuasar/Kronos-Tokenizer-base | 4.0M   | MIT     | ≤32  | tokeniser used with the models above     |

Code: `shiyu-coder/Kronos` (MIT). Not measured on this host.

### E3. Deep forecasting libraries (training code, not weights)

| Project                            | Licence    | Note                                                                       |
| ---------------------------------- | ---------- | -------------------------------------------------------------------------- |
| Nixtla/neuralforecast              | Apache-2.0 | PatchTST, iTransformer, N-HiTS, TFT, TimeMixer and others with one trainer |
| thuml/Time-Series-Library          | MIT        | long-horizon forecasting and anomaly-detection implementations             |
| yuqinie98/PatchTST                 | Apache-2.0 | reference implementation                                                   |
| Nixtla/statsforecast               | Apache-2.0 | classical statistical baselines                                            |
| ibm-granite/granite-tsfm           | Apache-2.0 | IBM's time-series foundation model code                                    |
| amazon-science/chronos-forecasting | Apache-2.0 | Chronos code                                                               |
| google-research/timesfm            | Apache-2.0 | code only; the weights licence is separate                                 |
| SalesforceAIResearch/uni2ts        | Apache-2.0 | Moirai code (weights CC-BY-NC-4.0)                                         |

Their parameter counts are in the millions: the card's memory goes to data and batch size, not
to weights.

## F. Prediction: tabular models and anomalies

### F1. Tabular foundation models and boosted trees

| Model                                   | Params | Licence                                | Tier | Note                                              |
| --------------------------------------- | ------ | -------------------------------------- | ---- | ------------------------------------------------- |
| Prior-Labs/tabpfn_3_5                   | ~100M  | other (TabPFN licence, non-commercial) | ≤32  | small-sample classification and regression        |
| general-forecast/tabicl-v2-classifier   | 27.6M  | BSD-3-Clause                           | ≤32  | classification; a regressor variant exists        |
| nvidia/Kumo-Tabular                     | ~4.2B  | OpenMDW-1.1                            | ≤32  | BF16 about 9 GB; tabular prediction               |
| XGBoost, LightGBM, CatBoost (libraries) | —      | Apache-2.0, MIT, Apache-2.0            | CPU  | the practical baseline for credit and risk models |

### F2. Anomaly and drift detection

Capability `anomaly-detection` (omitted): its two candidate libraries are on
[the capability's candidates page](../anomaly-detection/2026-12-26-quant-finance-candidates.md).
The adversarial-detection part of `alibi-detect` belongs to compliance and safety
(`safety-filtering`), not this capability.

## G. Decision and optimisation

### G1. Reinforcement-learning trading frameworks and offline RL

Capability `policy-learning` (omitted): its six candidate frameworks are on
[the capability's candidates page](../policy-learning/2026-12-26-quant-finance-candidates.md).

### G2. Optimisation solvers

| Project         | Licence    | Note                                                   |
| --------------- | ---------- | ------------------------------------------------------ |
| cvxpy/cvxpy     | Apache-2.0 | convex optimisation for portfolio construction         |
| google/or-tools | Apache-2.0 | combinatorial optimisation (scheduling and allocation) |

These are deterministic solvers, not a model capability: no catalog entry names them.

## H. Factors and causality

### H1. Symbolic regression and alpha mining

Capability `symbolic-regression` (omitted): its four candidate projects are on
[the capability's candidates page](../symbolic-regression/2026-12-26-quant-finance-candidates.md).
`AlphaGPT` and `alphagen` train with reinforcement learning; they are listed there for the
formula they produce, and the training side belongs to `policy-learning`.

### H2. Causal inference

Capability `causal-inference` (omitted): its three candidate libraries are on
[the capability's candidates page](../causal-inference/2026-12-26-quant-finance-candidates.md).

## I. Development support: code models and fine-tuning bases

| Model                                       | Params           | Licence                  | Tier position                                     | Note                          |
| ------------------------------------------- | ---------------- | ------------------------ | ------------------------------------------------- | ----------------------------- |
| Qwen/Qwen3-Coder-Next                       | 79.7B            | Apache-2.0               | 32 to 64 at Q4 about 48 GB                        | code generation and review    |
| Qwen/Qwen3-Coder-30B-A3B-Instruct           | 30.5B, 3B active | Apache-2.0               | ≤32 at Q4 about 18 GB; Q8 about 33 GB in 32 to 64 | code, SQL, factor expressions |
| deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct | 15.7B MoE        | other (DeepSeek licence) | ≤32 at Q4 about 10 GB                             | lightweight code generation   |

Code retrieval (`code-retrieval`, chosen) uses `minishlab/blink-code-16M`, listed once with the
embeddings in C1. Fine-tuning bases are training input, not a model capability, and are listed
here rather than under text signals.

### Fine-tuning bases (training input, not a capability)

| Model                            | Params | Licence                   | Tier | Note |
| -------------------------------- | ------ | ------------------------- | ---- | ---- |
| Qwen/Qwen3-0.6B                  | 0.75B  | Apache-2.0                | ≤32  |      |
| Qwen/Qwen3-4B                    | 4.02B  | Apache-2.0                | ≤32  |      |
| meta-llama/Llama-3.2-3B-Instruct | 3.21B  | Llama 3.2 licence (gated) | ≤32  |      |
| google/gemma-3-4b-it             | 4.30B  | Gemma Terms (gated)       | ≤32  |      |

The 2026 sweep retires a 2025 model when a newer release supersedes it; no 2026-generation base
was listed for this role. The general LLMs of D1 also write code. A code model can produce
plausible but wrong logic: trading logic needs human review and a backtest before use.

## J. Compliance and safety

| Model                               | Params | Licence                      | Tier | Note                                 |
| ----------------------------------- | ------ | ---------------------------- | ---- | ------------------------------------ |
| ibm-granite/granite-guardian-4.1-8b | 8.4B   | Apache-2.0                   | ≤32  | input and output risk classification |
| mistralai/Shieldstral-1.0-3B        | 3.8B   | Apache-2.0                   | ≤32  | safety filtering                     |
| Qwen/Qwen3Guard-Gen-8B              | 8.2B   | Apache-2.0                   | ≤32  | safety filtering                     |
| meta-llama/Llama-Guard-4-12B        | 12.0B  | other (Llama licence, gated) | ≤32  | safety filtering                     |
| google/shieldgemma-2-4b-it          | 4.3B   | Gemma Terms (gated)          | ≤32  | safety filtering                     |

The guardrail models serve `safety-filtering` (omitted). PII redaction is the separate
capability `pii-redaction` (omitted); its candidate `openai/privacy-filter` is on
[the capability's candidates page](../pii-redaction/2026-12-26-quant-finance-candidates.md).

## K. Evaluation benchmarks

| Dataset                                                            | Licence             | Note                                      |
| ------------------------------------------------------------------ | ------------------- | ----------------------------------------- |
| FinanceBench (PatronusAI/financebench)                             | CC-BY-NC-4.0        | financial question answering over filings |
| FinEval (SUFE-AIFLM-Lab/FinEval)                                   | CC-BY-NC-SA-4.0     | Chinese finance benchmark                 |
| FinQA (ibm-research/finqa)                                         | CC-BY-4.0           | numerical question answering over reports |
| TAT-QA (next-tat/TAT-QA)                                           | CC-BY-4.0           | table-and-text question answering         |
| FinanceMTEB datasets (FinanceMTEB/FinanceBench, FinanceMTEB/TATQA) | licence not checked | retrieval embedding benchmark             |

FinanceMTEB measures retrieval embeddings (`text-embedding`); the other four measure question
answering over filings and reports. Benchmark scores are publisher or third-party results, not
host measurements. Validate on the department's own labelled samples, especially for Chinese
data. Judging answers by a dedicated reward model is not a separate capability: the general text
model serves it under `text-classification` and `text-generation`.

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

- [Local model survey at 96 GB (2026-12-18)](../workstation/2026-12-18-local-model-survey-at-96gb.md)
- Capability candidates for the kinds this page added:
  [entity and relation extraction](../entity-relation-extraction/2026-12-26-quant-finance-candidates.md),
  [anomaly and drift detection](../anomaly-detection/2026-12-26-quant-finance-candidates.md),
  [symbolic regression](../symbolic-regression/2026-12-26-quant-finance-candidates.md),
  [causal inference](../causal-inference/2026-12-26-quant-finance-candidates.md),
  [policy learning](../policy-learning/2026-12-26-quant-finance-candidates.md),
  [PII redaction](../pii-redaction/2026-12-26-quant-finance-candidates.md)
- Capability references: [document-ocr](../../reference/capabilities/document-ocr.md),
  [text-classification](../../reference/capabilities/text-classification.md),
  [speech-recognition](../../reference/capabilities/speech-recognition.md),
  [speech-synthesis](../../reference/capabilities/speech-synthesis.md),
  [audio-understanding](../../reference/capabilities/audio-understanding.md),
  [text-embedding](../../reference/capabilities/text-embedding.md),
  [reranking](../../reference/capabilities/reranking.md),
  [code-retrieval](../../reference/capabilities/code-retrieval.md),
  [text-generation](../../reference/capabilities/text-generation.md),
  [visual-understanding](../../reference/capabilities/visual-understanding.md)
- [System One decision models, intent routing and urgency (2026-12-09)](../text-classification/2026-12-09-decision-models-and-intent.md)
