---
subject: local-models:research:workstation:2026-12-18-local-model-survey-at-96gb
role: research
state: canonical
relations:
  informs:
    - ../../reference/capabilities/README.md
    - ../../plans/2026-12-14-local-models-roadmap.md
---

# Local model survey at 96 GB (2026-12-18)

On 2026-12-18 the owner widened this survey from 32 GB to 96 GB of device memory and asked for
it to leave no scenario out, time-series forecasting and tabular prediction included. Two
deployment targets apply: this Mac, whose 128 GiB of unified memory is shared with other work so
a GPU task must not fill it, and a single RTX 6000 Pro card with 96 GB of dedicated VRAM, where
the scenario experience is to move later. The owner also asked for one model in the 32 to 64 GB
weight tier and one in the 64 to 96 GB tier to be downloaded for measurement, for every model to
follow the repository's best-practice standard, and set one rule: when a newer model supersedes
an older one, the older retires.

This page replaces the earlier version of the same day, which had listed candidates from 2024
and 2025 only. It is written from a sweep of Hugging Face for releases of 2026. Nothing new was
measured on this host for this page: every number from this host is quoted from the capability
reference pages and their dated research, and every other figure is published metadata (release
date, parameter count, licence, file size, the publisher's own benchmark) or an estimate from the
parameter count. No chosen model changes. The two tier packages on disk were loaded and
smoke-tested later the same day, after this page was written; the record is
[llama.cpp smoke of the two tier packages](../capabilities/text-generation/2026-12-18-tier-packages-llama-smoke.md).

## How the 2026 sweep was made

- The sweep queried the Hugging Face API on 2026-12-18 in two ways: the repositories a
  publisher created in 2026 for 95 organisations (the model vendors and the quantising
  publishers: Qwen, zai-org, deepseek-ai, moonshotai, MiniMaxAI, mistralai, stepfun-ai, nvidia,
  baidu, inclusionAI, XiaomiMiMo, meituan-longcat, google, ibm-granite, allenai, HuggingFaceTB,
  microsoft, amazon, openai, CohereLabs, openbmb, ByteDance-Seed, tencent, LiquidAI, tiiuae,
  internlm, baichuan-inc, jinaai, BAAI, Snowflake, Alibaba-NLP, Zyphra, FunAudioLLM,
  ResembleAI, fishaudio, IndexTeam, kyutai, black-forest-labs, Tongyi-MAI, Wan-AI, HiDream-ai,
  stabilityai, lightx2v, apple, TencentARC, Prior-Labs, PaddlePaddle, opendatalab, lerobot,
  mlx-community, lmstudio-community, unsloth, ggml-org, bartowski, mradermacher and the rest),
  and 317 search terms. The raw output is in the ignored `build/evidence/landscape-2026-12-18/`:
  `sweep.log`, `orgs.json`, `terms.json` and `summary.txt` (95 organisation sections, 2,443
  lines).
- Every repository quoted below with a revision, a parameter count, a licence or a file size
  was read once more from `https://huggingface.co/api/models/<repo>?blobs=true`; that reply is
  `build/evidence/landscape-2026-12-18/candidates.json` (215 of 219 queries answered; the four
  that did not were names guessed for NVIDIA's 2026 embedders and are not cited). Vendor
  benchmark lines quoted in "Retirement" are in
  `build/evidence/landscape-2026-12-18/cards.md`.
- **Limits.** A model outside the 95 organisations and the 317 search terms is not covered.
  Gated repositories answered 401 and are named but not enumerated: `Qwen/Qwen4-35B-A3B-GGUF`,
  `Qwen/Qwen3.8-27B-GGUF`, `Qwen/Qwen3.5-122B-A10B-GGUF`,
  `ggml-org/Qwen3.5-122B-A10B-GGUF`, `google/gemma-4-31B-it-qat-q8_0-gguf`,
  `zai-org/GLM-4.7-Flash-GGUF`, `unsloth/Ling-3.2-air-GGUF`. The sweep filters by release date,
  so a 2025 model with no 2026 successor stays listed where it matters (for example
  `gpt-oss-120b`). Parameter counts are as the card or the safetensors header states them.
- **What the sweep shows.** Every family the catalog covers has a 2026 generation: the text
  line runs Qwen3.5 (February) to Qwen3.6 (April), Qwen3.8 (August) and Qwen4 (December), and
  zai's GLM-4.7-Flash (January) to GLM-5.3-Flash (August); vision-language is unified into the
  text models (Qwen3.8, Qwen3.5, Qwen4, GLM-5.3) alongside Nemotron-3.5-Super-VL and the 2026
  OCR models; audio adds Qwen3-ASR and Qwen3-TTS (January), VoxCPM2 and Voxtral Realtime;
  image and video add Qwen-Image-2.1, FLUX.2, Z-Image, HiDream-O1-Image, LTX-2.5 and
  Wan2.2-Animate; retrieval adds Qwen3-VL-Embedding and Reranker, harrier-oss and EmbeddingGemma
  2; time-series and tabular add Chronos-3, TimesFM 3.0, Timestral, TabPFN 3.5 and TabICL v2;
  3D adds TRELLIS.2. The two 2025 tier packages downloaded earlier that day (`gpt-oss-120b`,
  `GLM-4.5-Air`) are superseded in their tiers and retire.

## Verdict on the earlier survey

The survey of 2026-12-09 to 2026-12-12 covered the jobs this host's consumers use and measured
one model per job; each of the 16 chosen capabilities has numbers from this host. It is not
comprehensive as a landscape, in three ways:

1. **Memory ceiling.** The host work stayed within about 32 GB: the largest download is Qwen4's
   36 GB, the largest measured peak is LTX-2.5 at 31 GB, and two-stage video needed `--low-ram`.
   Anything that needs more was noted and dropped as "needs a larger quant and more memory"
   (`Qwen3.8-Flash-Next`), put aside for cost (Wan 2.2 TI2V-5B), or never considered: 70B-class
   dense and 100B-class mixture-of-experts text models, 72B vision-language models, 14B-class
   video models, and larger speech, music and retrieval models.
2. **Scenarios outside the catalog.** The catalog listed 26 capabilities at first; the seven
   without a consumer (speech-to-speech, speech translation, image perception, video editing, 3D
   generation, time-series forecasting, tabular prediction) were then added as `omitted`, so it
   now lists 33: 16 chosen, 2 untested and 15 omitted. Speaker diarization is already inside
   `voice-activity-detection`, and judging by a dedicated reward model is inside
   `instruction-extraction` and `text-classification`, where the general model was measured.
3. **Deployment axis.** All runtime experience is Mac-only: MLX conversions, Ollama MLX tags,
   `mflux`, `ltx-2-mlx`, `mlx-audio`, `mlx-vlm`, and the Apple runtime `laya-apple`. The survey
   had not recorded which artefact, format and licence cross to a CUDA single GPU.

## How device memory is estimated

- **Weights.** Total parameters × bytes per parameter, plus about 10% for embedding and output
  layers and scales. At two significant figures, 1B parameters need about 2.2 GB at BF16, about
  1.1 GB at FP8 or Q8, about 0.8 GB at Q6, and about 0.6 GB at Q4, MXFP4 or NVFP4. A
  mixture-of-experts model is sized by its total parameters, because every expert must be
  resident unless it is offloaded to system memory; its active parameters set its speed. Where
  a publisher's GGUF file was read in the sweep, its measured file size is given instead of an
  estimate.
- **Context.** The KV cache grows with the context. Dense 70B-class models with grouped-query
  attention need roughly 10 GB for a 32K context at 16-bit KV; hybrid or linear-attention models
  need far less (Qwen4 measured about 5 GB at 256K). KV quantisation cuts this by half or more.
- **Media models** add text encoders, VAEs and tile or frame buffers, so peak memory is higher
  than the weights. LTX-2.5, for one, carries a 12B Gemma text tower of 24.5 GB beside its 22B
  transformer.
- **Tiers.** At most 32 GB (what the earlier survey measured), 32 to 64 GB, and 64 to 96 GB.
- **The two deployment targets.** On this Mac the GPU shares 128 GiB of unified memory with
  every other process, and the owner's rule is that a GPU task must leave the rest usable: one
  tier package is loaded at a time, with a watchdog that stops it at 32 GiB of swap or memory
  pressure level 2. On an RTX 6000 Pro the 96 GB is dedicated VRAM with no swap: what overflows
  spills to host memory over PCIe and runs slowly.

## Scenario map: all 33 catalog capabilities

The status is the catalog's; the letter names the candidate section below. Sizes in the sections
are published file sizes where the sweep read the repository, otherwise this estimate from
published parameter counts; none is a measurement on this host.

| Capability                     | Status   | Section | 2026 note                                                    |
| ------------------------------ | -------- | ------- | ------------------------------------------------------------ |
| `text-generation`              | chosen   | A       | Qwen4-35B-A3B chosen; Qwen3.8-27B, Qwen3.5-122B-A10B         |
| `instruction-extraction`       | chosen   | A       | general text models                                          |
| `text-classification`          | chosen   | A       | general text models, `laya-*` alternatives                   |
| `code-completion`              | omitted  | B       | Qwen3-Coder-Next, Qwen3.8-27B                                |
| `translation`                  | omitted  | C       | Hy-MT3, TranslateGemma, Index-Translate                      |
| `visual-understanding`         | chosen   | D       | Qwen4-35B-A3B, Qwen3.8-27B, Nemotron-3.5-Super-VL            |
| `document-ocr`                 | chosen   | D       | GLM-OCR chosen; DeepSeek-OCR-2, PaddleOCR-VL-1.8             |
| `image-perception`             | omitted  | P       | RF-DETR, YOLO26, DepthPro2, Depth Anything 3, MoGe-2         |
| `audio-understanding`          | chosen   | E       | Qwen3-Omni-30B-A3B, Voxtral Realtime, MiniCPM-o-4.5          |
| `speech-to-speech`             | omitted  | E       | Qwen3-Omni, MiniCPM-o, Voxtral Realtime                      |
| `speech-translation`           | omitted  | E       | Qwen3-Omni, Voxtral Realtime, Kyutai hibiki                  |
| `speech-recognition`           | chosen   | F       | Qwen3-ASR chosen; Cohere transcribe 2.0, VibeVoice-ASR       |
| `speech-alignment`             | chosen   | F       | Qwen3-ForcedAligner-0.6B; no 2026 successor in the sweep     |
| `streaming-speech-recognition` | untested | F       | nemotron-3.5-asr-streaming-0.6b; VibeVoice-ASR-Streaming     |
| `speech-synthesis`             | chosen   | G       | Qwen3-TTS chosen; VoxCPM2, MOSS-TTS-v1.5, ZONOS3-Mini        |
| `music-generation`             | chosen   | H       | ACE-Step 1.5 chosen; stable-audio-3, SongGeneration-v2       |
| `sound-effect-generation`      | omitted  | H       | stable-audio-3 small-sfx, Dasheng-AudioGen                   |
| `source-separation`            | omitted  | H       | Demucs v4, BS-RoFormer                                       |
| `voice-activity-detection`     | omitted  | H       | Silero VAD, Nemotron-3-Diarization                           |
| `text-embedding`               | chosen   | L       | qwen3-embedding chosen; Qwen3-VL-Embedding, harrier-oss      |
| `multimodal-embedding`         | chosen   | L       | EmbeddingGemma 2 chosen; Qwen3-VL-Embedding-8B               |
| `reranking`                    | chosen   | L       | jina-reranker-v3.5 chosen; Qwen3-VL-Reranker-8B (Apache-2.0) |
| `code-retrieval`               | chosen   | L       | blink-code-16m chosen; no 2026 successor in the sweep        |
| `image-generation`             | chosen   | I       | FLUX.2-klein-4B and Z-Image-Turbo chosen; Qwen-Image-2.1     |
| `image-editing`                | omitted  | I       | Qwen-Image-2.1, flux-3-image-klein, LongCat-Image-Edit-Turbo |
| `video-generation`             | chosen   | J       | LTX-2.5 and LTX-2.3 chosen; Wan2.2-Animate, SCAIL-2          |
| `video-editing`                | omitted  | J       | Wan2.2-Animate, LongCat-Video-Avatar, SCAIL-2                |
| `3d-generation`                | omitted  | K       | TRELLIS.2, Hunyuan3D-2.1, Direct3D-v3                        |
| `time-series-forecasting`      | omitted  | M       | Chronos-3, TimesFM 3.0, Timestral, Granite PatchTST          |
| `tabular-prediction`           | omitted  | M       | TabPFN 3.5, TabICL v2, Kumo-Tabular                          |
| `safety-filtering`             | omitted  | N       | Granite Guardian 4.1, Shieldstral, privacy-filter            |
| `speculative-drafting`         | omitted  | N       | MTP heads of Qwen4 and Qwen3.8, Eagle3 drafters              |
| `computer-use`                 | untested | O       | Fara1.5-4B (catalog), Fara1.5-9B/27B, Sico-GUI, AgentWorld   |

The chosen models stay as they are. The 2026 generation changes what the tiers offer, not which
capability is needed.

## A. Text generation, reasoning and tools (chosen: `qwen4-35b-a3b`)

| Model (first release)                 | Parameters          | Fit at most 96 GB (published sizes)                                                  | Licence    |
| ------------------------------------- | ------------------- | ------------------------------------------------------------------------------------ | ---------- |
| `Qwen/Qwen4-35B-A3B` (2026-12-03)     | 56.8B, 3B active    | ggml-org Q8_0 45.6 GiB; Q4_K_M 30.6 GiB; unsloth UD-Q8_K_XL 58.0 GiB                 | Apache-2.0 |
| `Qwen/Qwen3.8-27B` (2026-08-05)       | 27.8B dense         | ggml-org BF16 50.1 GiB; Q8_0 26.6 GiB; Q4_K_M 18.1 GiB; NVFP4 17.7 GiB               | Apache-2.0 |
| `Qwen/Qwen3.5-122B-A10B` (02-24)      | 125.1B, 10B active  | unsloth UD-Q4_K_XL 71.7 GiB; MXFP4_MOE 69.5 GiB; UD-Q5_K_XL 85.6 GiB                 | Apache-2.0 |
| `zai-org/GLM-4.7-Flash` (01-19)       | 31.2B               | unsloth Q8_0 29.7 GiB; Q4_K_M 17.1 GiB; BF16 55.8 GiB                                | MIT        |
| `mistralai/Mistral-Small-4-119B-2603` | 119.4B              | BF16 shards about 113 GiB; Q4 estimate about 65 to 70 GiB                            | Apache-2.0 |
| `inclusionAI/Ling-3.2-air` (11-23)    | 127.9B              | bartowski IQ4_XS 66.2 GiB; Q4_K_M about 73.8 GiB                                     | MIT        |
| `stepfun-ai/Step-3.7-Flash` (05-23)   | 201.4B              | official GGUF IQ3_XXS 70.6 GiB; IQ4_XS 97.8 GiB (over)                               | Apache-2.0 |
| `google/gemma-4-31B-it` (03-11)       | 31.3B               | official QAT q4_0 GGUF 16.4 GiB; mmproj 1.1 GiB                                      | Apache-2.0 |
| `zai-org/GLM-5.3-Flash` (08-25)       | 321.3B              | unsloth UD-IQ1_S 86.7 GiB; UD-IQ1_M 90.9 GiB; UD-Q2_K_XL 101.3 GiB (1 to 2 bit only) | MIT        |
| `openai/gpt-oss-120b` (2025-08-04)    | 116.8B, 5.1B active | native MXFP4 59.0 GiB; no 2026 successor in `openai`                                 | Apache-2.0 |

The earlier page's 2025 rows (Qwen3-235B-A22B, Qwen2.5-72B, Llama-3.3-70B,
DeepSeek-R1-Distill-Llama-70B, Seed-OSS-36B, Hunyuan-A13B, Llama-4-Scout, Qwen3-32B and
30B-A3B, gemma-3-27b-it) are superseded by these lines for this host's text work and are kept
in git history. `deepseek-ai/DeepSeek-V4-Flash` (290.9B, MIT, 2026-04-22) and
`DeepSeek-V4-Flash-0731` (304.2B) are far above 96 GB at Q4 (about 160 GB for the first), and
the smallest 2026 GGUF read for the line, V4.1-Flash's, starts above 200 GiB. `Qwen/Qwen3.6-35B-A3B`
(2026-04-15) and `Qwen/Qwen3.5-35B-A3B` / `Qwen3.5-27B` (2026-02-24) are earlier steps of the Qwen
line, superseded by Qwen4 and Qwen3.8.

## B. Code completion (omitted)

| Model                                    | Parameters | Fit at most 96 GB       | Licence    |
| ---------------------------------------- | ---------- | ----------------------- | ---------- |
| `Qwen/Qwen3-Coder-Next` (01-30)          | 79.7B      | Q4 estimate about 48 GB | Apache-2.0 |
| `Qwen/Qwen3.8-27B`, `Qwen/Qwen4-35B-A3B` | above      | above                   | above      |
| `moonshotai/Kimi-K3`                     | 2.78T      | does not fit            | see card   |

The omission stands: no consumer produces code with a model on this host. Any general text
model above also fills this role when a consumer appears.

## C. Translation (omitted)

| Model                                       | Parameters   | Fit at most 96 GB                 | Licence      |
| ------------------------------------------- | ------------ | --------------------------------- | ------------ |
| `tencent/Hy-MT3-7B` (2026-11-17)            | 7.5B         | GGUF Q8_0 8.1 GiB; Q4_K_M 4.8 GiB | Apache-2.0   |
| `tencent/Hy-MT3` 30B-A3B, 1.8B              | 30B, 1.8B    | well under 32 GB                  | see card     |
| `google/translategemma-*` (2026-01-12)      | 4B, 12B, 27B | BF16 up to about 60 GB            | Gemma Terms  |
| IndexTeam `Index-Translate` 2B, 9B, 35B-A3B | 2B to 35B    | well under 96 GB; GGUF published  | Apache-2.0   |
| `facebook/seamless-m4t-v2-large` (2025)     | 2.3B         | BF16 about 5 GB                   | CC-BY-NC-4.0 |

The omission stands: a whole book translates in the general model's context and was measured
well.

## D. Vision-language understanding and document OCR (chosen: `qwen4-35b-a3b`, `glm-ocr`)

| Model                                                        | Parameters         | Fit at most 96 GB (published sizes)                        | Licence     |
| ------------------------------------------------------------ | ------------------ | ---------------------------------------------------------- | ----------- |
| `Qwen/Qwen4-35B-A3B` (2026-12-03)                            | 56.8B, 3B active   | Q8_0 45.6 GiB + mmproj-Q8_0 0.6 GiB                        | Apache-2.0  |
| `Qwen/Qwen3.8-27B` (2026-08-05)                              | 27.8B dense        | BF16 50.1 GiB + mmproj-BF16 0.9 GiB; Q8_0 26.6 GiB         | Apache-2.0  |
| `Qwen/Qwen3.5-122B-A10B` (2026-02-24)                        | 125.1B, 10B active | UD-Q4_K_XL 71.7 GiB                                        | Apache-2.0  |
| `nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B` (2026-10-12) | 124.5B, 12B active | Q4_0 67.1 GiB + mmproj-BF16 1.6 GiB; NVFP4 71.6 GiB        | OpenMDW-1.1 |
| `Qwen/Qwen3-VL-32B-Instruct` (2025-10-19)                    | 33.4B dense        | GGUF Q8_0 32.4 GiB, Q4_K_M 18.4 GiB; mmproj 0.7 to 1.1 GiB | Apache-2.0  |
| `Qwen/Qwen3-VL-30B-A3B-Instruct` (2025-09-30)                | 31.1B, 3B active   | Q4 estimate about 18 GB                                    | Apache-2.0  |
| `Qwen/Qwen2.5-VL-72B-Instruct` (2025)                        | 72B dense          | Q4 estimate about 44 to 50 GB                              | Apache-2.0  |
| `openbmb/MiniCPM-V-4.7-35B-A3B` (2026-10-07)                 | 35.2B, 3B active   | BF16 about 70 GB; Q4 about 21 GB                           | Apache-2.0  |
| `stepfun-ai/Step-3.7-Flash` (2026-05-23)                     | 201.4B             | IQ3_XXS 70.6 GiB                                           | Apache-2.0  |

Document OCR, chosen `glm-ocr`: `zai-org/GLM-OCR` (2026-01-30, 1.3B, MIT, chosen and measured)
stays. The 2026 challengers for structured output are `deepseek-ai/DeepSeek-OCR-2` (2026-01-27,
3.4B, Apache-2.0),
`PaddlePaddle/PaddleOCR-VL-1.8` (2026-08-31, 1.0B, Apache-2.0; 1.6 on 2026-05-27),
`baidu/Unlimited-OCR` (2026-06-19, 3.3B, MIT) and `baidu/Unlimited-OCR-2` (2026-10-26, 3.3B,
MIT), plus `openbmb/MiniCPM-OCR-1.0`, `nvidia/NVIDIA-Nemotron-Parse-2.0`,
`ibm-granite/granite-docling-v2-2b`, `opendatalab/MinerU2.5-Pro`, `datalab-to/chandra-ocr-2`
(5.3B), `surya-ocr-2.5` and `ATH-MaaS/OvisOCR3`. All fit well under 32 GB; the 96 GB tier adds
nothing here.

## E. Audio understanding, omni, speech-to-speech and speech translation (chosen: `qwen2-audio-7b`; the latter two omitted)

| Model                                                     | Parameters       | Fit at most 96 GB                   | Licence    |
| --------------------------------------------------------- | ---------------- | ----------------------------------- | ---------- |
| `Qwen/Qwen3-Omni-30B-A3B-Instruct` (2025-09-20)           | 35.3B, 3B active | BF16 about 61 GB; MLX 8-bit 38.8 GB | see card   |
| `Qwen/Qwen2.5-Omni-7B` (2025)                             | 7B               | BF16 about 16 GB                    | Apache-2.0 |
| `mistralai/Voxtral-Mini-4B-Realtime-2602` (01-21)         | 4.4B             | BF16 8.3 GB                         | Apache-2.0 |
| `openbmb/MiniCPM-o-4_5` (2026-02-03)                      | 9.4B             | BF16 about 17 GB                    | Apache-2.0 |
| inclusionAI `Ming-flash-omni-2.0`, `Ming-3.0-audio-flash` | see cards        | under 96 GB                         | see cards  |
| `stepfun-ai/Step-Audio-R1.1`                              | 33.5B            | Q4 estimate about 18 GB             | see card   |
| `kyutai/moshika-rag` (2026)                               | 8.4B             | BF16 about 17 GB                    | CC-BY-4.0  |
| `kyutai/hibiki-zero-3b`                                   | 3B               | speech translation, under 32 GB     | CC-BY-4.0  |

Omni and Voxtral listen to audio and video and answer in text; Moshi is a full-duplex speech
model. The measured `qwen2-audio-7b` is weak at Chinese emotion, so this row is the first place
a larger model would be measured if a consumer needs it. Speech-to-speech and speech
translation stay omitted: no consumer holds a spoken conversation or translates speech.

## F. Speech recognition, alignment and streaming (chosen: `qwen3-asr-1-7b`; streaming untested)

| Model                                                    | Parameters | Licence     | Note                                 |
| -------------------------------------------------------- | ---------- | ----------- | ------------------------------------ |
| `Qwen/Qwen3-ASR-1.7B`, `0.6B` (2026-01-28)               | 2.3B, 0.6B | Apache-2.0  | chosen and measured                  |
| `CohereLabs/cohere-transcribe-2.0` (12-04)               | 2.1B       | Apache-2.0  | 2.0-nano 0.46B; 03-2026 2.1B         |
| `microsoft/VibeVoice-ASR` (2026-01-21)                   | 8.7B       | MIT         | HF variant 8.3B (2026-03-02)         |
| `microsoft/VibeVoice-ASR-Streaming-7B`                   | 7B         | MIT         | streaming candidate                  |
| `nvidia/nemotron-3.5-asr-streaming-0.6b`                 | 0.6B       | OpenMDW-1.1 | installed, streaming untested        |
| `nvidia/Nemotron-3.5-Transcribe-30B-A4B`                 | 30B        | see card    | under 96 GB at Q4                    |
| `XiaomiMiMo/MiMo-V2.5-ASR`                               | 7.6B       | see card    | under 96 GB at Q4                    |
| `FunAudioLLM/Fun-ASR-Nano-2512`                          | 0.8B       | Apache-2.0  | small alternative                    |
| `ibm-granite/granite-speech-4.1-2b`, `5.0-470m-turboctc` | 2B, 0.5B   | Apache-2.0  | small alternatives                   |
| `openai/whisper-large-v3-turbo` (2025)                   | 0.81B      | MIT         | MLX and CUDA; translation to English |
| `nvidia/parakeet-tdt-0.6b-v3`, `canary-qwen-2.5b`        | 0.6B, 2.5B | CC-BY-4.0   | 2025 alternatives                    |

All fit well under 32 GB; the 96 GB envelope adds nothing to this scenario. Alignment keeps
`qwen3-forced-aligner-0-6b`; the sweep found no 2026 successor.

## G. Speech synthesis and voice cloning (chosen: `qwen3-tts-1-7b`)

| Model                                                                  | Parameters | Licence    |
| ---------------------------------------------------------------------- | ---------- | ---------- |
| `Qwen/Qwen3-TTS-12Hz-1.7B-Base` (01-21)                                | 1.9B       | Apache-2.0 |
| `openbmb/VoxCPM2` (2026-04-03)                                         | 2.3B       | Apache-2.0 |
| `openbmb/MOSS-TTS-v1.5`                                                | 8.5B       | Apache-2.0 |
| `Zyphra/ZONOS3-Mini` (2026-11-09)                                      | small      | Apache-2.0 |
| `FunAudioLLM/Fun-CosyVoice3-0.5B-2512`                                 | 0.5B       | Apache-2.0 |
| `IndexTeam/IndexTTS-2.5`                                               | see card   | see card   |
| `kyutai/pocket-tts`, `KittenML/kitten-tts-2`, `Supertone/supertonic-3` | small      | see cards  |
| `Fish-Audio/Drama-3`                                                   | 35.9B      | see card   |
| `boson-ai/higgs-audio-v3-tts-4b`                                       | 4B         | see card   |

All fit under 32 GB at quantised weights; the tier adds nothing here.

## H. Music, sound, separation and voice activity (chosen: `ace-step-1-5`)

| Model                                                             | Parameters | Licence        | Scenario                                             |
| ----------------------------------------------------------------- | ---------- | -------------- | ---------------------------------------------------- |
| `ACE-Music/Ace-Step1.5` (chosen)                                  | small      | MIT            | music                                                |
| `stabilityai/stable-audio-3-medium` (05-17)                       | 2.3B       | see card       | music, sound effects; small-sfx and small-music 0.6B |
| `Dasheng-AudioGen` (2026)                                         | 2.2B       | Apache-2.0     | sound effects                                        |
| `SongGeneration-v2`                                               | see card   | see card       | song with lyrics                                     |
| `YuE2`                                                            | 7B         | CC-BY-NC-4.0   | song with sung lyrics                                |
| `HeartMuLa`                                                       | see card   | see card       | song generation                                      |
| `MiniMaxAI/MiniMax-Music3` (08-07)                                | 2.4B       | see card       | music                                                |
| `google/magenta-realtime-2`, `-3`                                 | see card   | see card       | realtime music                                       |
| Demucs v4, BS-RoFormer                                            | small      | MIT / see card | source separation (omitted)                          |
| Silero VAD, `nvidia/Nemotron-3-Diarization`, pyannote, Sortformer | small      | see cards      | voice activity and diarization (omitted)             |

Nothing here needs the 96 GB tier.

## I. Image generation and editing (chosen: `flux2-klein-4b-q4`, `z-image-turbo-q4`; editing omitted)

| Model                                                                             | Parameters | Fit at most 96 GB                                        | Licence        |
| --------------------------------------------------------------------------------- | ---------- | -------------------------------------------------------- | -------------- |
| `Qwen/Qwen-Image-2.1` (2026-09-14)                                                | 7.1B       | BF16 about 16 GB; mflux 0.24.0 carries `qwen_image_21()` | other see card |
| `Qwen/Qwen-Image-2.1-Turbo` (2026-10-09)                                          | 7.1B       | BF16 about 16 GB; mflux `qwen_image_21_turbo()`          | other see card |
| `Qwen/Qwen-Image-2512` (2025-12-30)                                               | 20.4B      | BF16 about 40 GB; Q4 about 12 GB                         | Apache-2.0     |
| `black-forest-labs/FLUX.2-klein-4B` (01-14)                                       | 3.9B       | chosen at Q4                                             | Apache-2.0     |
| `black-forest-labs/FLUX.2-klein-9B`                                               | 9B         | BF16 about 18 GB                                         | see card       |
| `black-forest-labs/flux-3-image-klein` (10-13)                                    | 5.5B       | BF16 about 11 GB                                         | other          |
| `Tongyi-MAI/Z-Image` (2026-01-23)                                                 | 6.2B       | chosen as turbo at Q4                                    | Apache-2.0     |
| `HiDream-ai/HiDream-O1-Image` (2026-05-08)                                        | 8.8B       | BF16 about 18 GB                                         | MIT            |
| `zai-org/GLM-Image` (2026-01-08)                                                  | see card   | see card                                                 | see card       |
| `meituan-longcat/LongCat-Image-Edit-Turbo` (02-03)                                | see card   | editing (omitted)                                        | Apache-2.0     |
| Krea-2, Ideogram-4.6, SeedVR2 (upscaling), `HunyuanImage-3.0-Instruct-Distil` 83B | up to 83B  | 83B needs 64 to 96 GB at Q4 to Q8                        | see cards      |

The tiers let the 7 to 20B models run at BF16 and larger canvases; editing and upscaling stay
omitted.

## J. Video generation, editing and avatars (chosen: `ltx-2-5-q8`, `ltx-2-3-q8`; editing omitted)

| Model                                                                | Parameters           | Licence    | Note                                                                |
| -------------------------------------------------------------------- | -------------------- | ---------- | ------------------------------------------------------------------- |
| `Lightricks/LTX-2.5` (2026-07-23)                                    | 22B + 12B text tower | other      | chosen at MLX q8; int8 and NVFP4 weights published (20.0, 17.4 GiB) |
| `Lightricks/LTX-2.3` (2026-03-04)                                    | 22B                  | other      | chosen at MLX q8                                                    |
| `Wan-AI/Wan2.2-Animate-2-14B-Diffusers` (08-06)                      | 16.4B                | Apache-2.0 | animation and avatar (editing omitted)                              |
| `Wan-AI/Wan-Dancer-14B` (2026-07-10)                                 | 14B                  | Apache-2.0 | dance video                                                         |
| `Wan-AI/Wan2.2-S2V-14B`, Wan2.2 T2V/I2V-A14B, TI2V-5B                | 14B, 5B              | Apache-2.0 | 2025 line, licence-clean alternatives                               |
| `zai-org/SCAIL-2` (2026-06-09)                                       | see card             | MIT        | avatar video                                                        |
| `meituan-longcat/LongCat-Video-Avatar-1.6`                           | see card             | MIT        | avatar video                                                        |
| `Skywork/SkyReels-V3-A2V-19B`                                        | 19B                  | see card   | audio-to-video                                                      |
| `MiniMaxAI/MiniMax-H3` (2026-07-28)                                  | 33.1B                | other      | video generation                                                    |
| `tencent/WeMM-Video-2B/4B/9B/35B-A3B`                                | 2B to 35B            | see card   | video understanding                                                 |
| HunyuanVideo-1.5, HunyuanVideo 13B, FramePack, CogVideoX-5B, Mochi-1 | 5B to 13B            | see cards  | earlier generations                                                 |

Nothing here was run on this host beyond the measured LTX-2.3 and 2.5 (LTX-2.5 at 16 seconds
peaked at 31 GB). The 96 GB tier lets a 13 to 14B video model run at BF16 or 8-bit, where the
LTX measurements here already needed quantised weights.

## K. 3D generation (omitted)

| Model                                                                     | Size            | Licence   | Note                          |
| ------------------------------------------------------------------------- | --------------- | --------- | ----------------------------- |
| `microsoft/TRELLIS.2-4B` (2025-12-01), `Comfy-Org/TRELLIS.2` (2026-05-15) | 4B, about 10 GB | MIT       | CUDA `trellis-2`; under 32 GB |
| Hunyuan3D-2.1, TripoSG, Direct3D-v3, SPAR3D, InstantMesh, Stable Fast 3D  | small to 4B     | see cards | under 96 GB                   |

No consumer needs 3D assets; nothing was run here.

## L. Retrieval: embedding, reranking, code retrieval

| Model                                                               | Parameters      | Status here                               | Licence      |
| ------------------------------------------------------------------- | --------------- | ----------------------------------------- | ------------ |
| `Qwen/Qwen3-VL-Embedding-2B`, `8B` (2026-01-07)                     | 2.1B, 8.1B      | public; multimodal                        | Apache-2.0   |
| `Qwen/Qwen3-VL-Reranker-2B`, `8B` (2026-01-07)                      | 2.1B, 8.8B      | public; the commercial reranker candidate | Apache-2.0   |
| `microsoft/harrier-oss-v1-0.6b`, `270m`, `27b` (03-30)              | 0.3B, 0.6B, 27B | public                                    | MIT          |
| `google/embeddinggemma-2` (2026-09-14)                              | 0.7B            | derived from chosen embeddinggemma-2      | Apache-2.0   |
| `Qwen/Qwen3-Embedding-0.6B`, `4B`, `8B` (2025)                      | 0.6B to 8B      | chosen, measured (Ollama)                 | Apache-2.0   |
| `jinaai/jina-embeddings-v5-text-small`, `nano` (01-22)              | 0.6B, 0.2B      | public                                    | CC-BY-NC-4.0 |
| `jinaai/jina-reranker-v3.5` (2026-07-14)                            | 0.6B            | chosen, measured                          | CC-BY-NC-4.0 |
| `nvidia/Nemotron-3-Embed-1B-BF16` (2026-07-14)                      | 1.1B            | public                                    | see card     |
| `Alibaba-NLP/UEmbed-2B/4B/9B`, `core-reranker-2b/8b` (07-29, 08-30) | 2B to 9B        | public                                    | CC-BY-4.0    |
| `ibm-granite/granite-embedding-97m/311m-multilingual-r2` (04-20)    | 0.1B, 0.3B      | public                                    | Apache-2.0   |
| `mistralai/Mistral-Multimodal-Embed-1B` (11-18)                     | 1B              | public                                    | see card     |
| `laion/clap2` (2026-10-26)                                          | see card        | public                                    | Apache-2.0   |
| `Qwen/Qwen3-Reranker-0.6B/4B/8B` (2025)                             | 0.6B to 8B      | public; the roadmap names it              | Apache-2.0   |
| `minishlab/blink-code-16M` (chosen), `potion-code-16M`              | 16M             | chosen, measured on CPU                   | see cards    |

Everything here was already under 32 GB; the 27B harrier embedder fits at Q8 (about 28 GB). The
sweep found no 2026 successor to the 16M CPU code-retrieval model.

## M. Time-series forecasting and tabular prediction (omitted)

| Model                                                                         | Size        | Licence     | Scenario    |
| ----------------------------------------------------------------------------- | ----------- | ----------- | ----------- |
| `amazon/Chronos-3` tiny, mini, small, base, large (11-27 to 11-30)            | up to 1.5B  | Apache-2.0  | forecasting |
| `google/timesfm-2.5-200m-transformers` (02-19), `timesfm-3.0-pytorch` (08-24) | 0.2B, 0.3B  | Apache-2.0  | forecasting |
| `ibm-granite/granite-timeseries-patchtst-fm-r2` (08-07), `ttm-r3` (05-21)     | 0.4B, small | Apache-2.0  | forecasting |
| `mistralai/Timestral-5M/28M/123M/209M` (10-14)                                | up to 0.2B  | see card    | forecasting |
| `Prior-Labs/tabpfn_3_5` (09-09), `tabpfn_3`, `tabpfn_2_6`                     | about 100M  | see cards   | tabular     |
| `general-forecast/tabicl-v2-classifier`, `-regressor` (10-09)                 | about 100M  | see cards   | tabular     |
| `nvidia/Kumo-Tabular` (09-01), Kumo Tabular-Language-Predictor 4.2B           | 4.2B        | OpenMDW-1.1 | tabular     |

These need well under 1 GB except Chronos-3 large and Kumo's 4.2B, which need a few GB; they run
on CPU or one GPU. They are listed because the scenario has its own row, not because 96 GB
changes anything. No consumer on this host has asked for one.

## N. Safety filtering, judging and speculative drafting (both omitted)

| Model                                                                                                                       | Parameters   | Licence    | Note                                  |
| --------------------------------------------------------------------------------------------------------------------------- | ------------ | ---------- | ------------------------------------- |
| `ibm-granite/granite-guardian-4.1-8b` (2026-04-16)                                                                          | 8.4B         | Apache-2.0 | screening                             |
| `mistralai/Shieldstral-1.0-3B` (2026-07-16)                                                                                 | 3.8B         | Apache-2.0 | screening                             |
| `openai/privacy-filter` (2026-04-17)                                                                                        | 1.4B         | Apache-2.0 | PII token classification              |
| `Qwen/Qwen3Guard-*` (2025), Llama-Guard-4-12B, ShieldGemma 2, `openai/gpt-oss-safeguard` (2025)                             | 0.6B to 12B  | see cards  | earlier screening lines               |
| `GLiNER2` privacy filter, SingGuard-2b/4b, Horizon-Labs prompt-injection-guard                                              | small        | see cards  | screening                             |
| Qwen4 MTP heads (Q8_0 1.9 GiB, Q4_0 1.0 GiB, BF16 3.5 GiB), Qwen3.8 MTP (2.9 GiB Q8_0) and DFlash (3.6 GiB)                 | under 6 GiB  | Apache-2.0 | speculative drafting companion files  |
| `nvidia/gpt-oss-120b-Eagle3-v3` (03-28), `amazon/gpt-oss-120b-p-eagle` (02-09), `RedHatAI/gemma-4-31B-it-speculator.eagle3` | 0.8B to 1.7B | see cards  | Eagle3 drafters for the retired model |

All fit under 32 GB; omissions stand. The MTP heads are separate files beside the GGUF weights
and ship with the models themselves; `llama-server` uses them when they are loaded.

## O. Computer-use and agentic models (untested: `fara-1-5-4b`)

| Model                                         | Parameters        | Licence   | Note                            |
| --------------------------------------------- | ----------------- | --------- | ------------------------------- |
| `microsoft/Fara1.5-4B` (catalog), `9B`, `27B` | 4.5B, 9.4B, 27.4B | MIT       | GUI agents; 4B chosen, untested |
| `microsoft/Sico-GUI-4B/9B`                    | 4B, 9B            | see card  | GUI grounding                   |
| `inclusionAI/UI-Venus`                        | see card          | see card  | GUI agent                       |
| `Qwen/Qwen-AgentWorld-35B-A3B` (06-22)        | 35B, 3B           | see card  | world model for agents          |
| `Qwen/Qwen-Drive-1.0-4B`                      | 4B                | see card  | driving                         |
| OpenCUA-32B, ShowUI                           | 32B, small        | see cards | GUI agents                      |

Robot control with vision-language-action models (GR00T-N1.7-3B, pi0.5, SmolVLA, Cosmos3,
Alpamayo2) is out of scope: no robot on this host. Training or fine-tuning is out of scope too:
this survey is inference only.

## P. Image perception (omitted)

| Model                                                                             | Size              | Licence                                | Note                       |
| --------------------------------------------------------------------------------- | ----------------- | -------------------------------------- | -------------------------- |
| `Roboflow/rf-detr-nano`, `-small`, `-medium`, `-base`, `-large`, `-seg-*` (05-11) | 0.0B class, small | Apache-2.0                             | detection and segmentation |
| `Ultralytics/YOLO26` (01-26)                                                      | small             | AGPL-3.0                               | detection                  |
| `PaddlePaddle/PP-DocLayoutV3_safetensors` (01-20)                                 | small             | Apache-2.0                             | document layout            |
| `apple/DepthPro2-S/H/B/L` (11-05), `DepthPro2-focal/coreml`                       | 0.0B to 0.9B      | see card                               | depth                      |
| `Comfy-Org/Depth-Anything-3`, `depth-anything/DA3-LARGE-1.1`                      | 0.4B              | Apache-2.0 (DA3-LARGE is CC-BY-NC-4.0) | depth                      |
| `bonsaiai/moge-2-vitl`, `-vits` (12-08)                                           | ViT class         | MIT                                    | depth and geometry         |

All fit under 32 GB and run on one GPU or CPU; no consumer needs pixel-level measurement, so the
omission stands.

## What the 32 to 96 GB tiers add

- **At most 32 GB.** Every chosen capability is measured here. Most 2026 releases fit too:
  Qwen4 at Q4_K_M 30.6 GiB, Qwen3.8-27B at Q4_K_M 18.1 GiB, GLM-4.7-Flash at Q4_K_M 17.1 GiB,
  gemma-4-31B QAT 16.4 GiB, VoxCPM2 2.3B, FLUX.2-klein-4B, Z-Image, GLM-OCR, DeepSeek-OCR-2,
  Qwen3-ASR and Qwen3-TTS, EmbeddingGemma 2, Qwen3-VL-Reranker-2B.
- **32 to 64 GB.** Qwen4-35B-A3B at Q8_0 45.6 GiB (the tier package on disk), Qwen3.8-27B at
  BF16 50.1 GiB or Q8_0 26.6 GiB, Qwen3-VL-32B at Q8_0 32.4 GiB, GLM-4.7-Flash at BF16 55.8 GiB,
  Qwen3.6-35B-A3B at BF16 about 80 GB is over this tier, gemma-4-26B-A4B at BF16 about 52 GB.
- **64 to 96 GB.** Qwen3.5-122B-A10B at UD-Q4_K_XL 71.7 GiB (or MXFP4_MOE 69.5 GiB);
  Nemotron-3.5-Super-VL-120B-A12B at Q4_0 67.1 GiB plus its BF16 mmproj 1.6 GiB (the tier
  package on disk); Ling-3.2-air at Q4_K_M about 73.8 GiB; Step-3.7-Flash at IQ3_XXS 70.6 GiB;
  GLM-5.3-Flash only at 1 to 2 bit (86.7 GiB at UD-IQ1_S to 101.3 GiB at UD-Q2_K_XL); Qwen3.5-122B-A10B at UD-Q5_K_XL 85.6 GiB;
  the 12 to 20B image models at BF16; 14B video models at 8-bit or BF16.

The tiers add capacity, not new scenarios: every job in the map already has a measured model at
32 GB or less, and the larger models are challengers, not gaps.

## The two tier packages on disk (2026-12-18)

One package per requested tier, from the newest generation that the installed `llama.cpp` 1.2.0
loads and whose licence is open, in the GGUF files the llama.cpp maintainers' organisation
(`ggml-org`) publishes. Both were downloaded on 2026-12-18 and are registered in
`catalog/models.toml` (runtime `llama-cpp`) with per-file size and SHA-256 records under
`catalog/weights/`, so `local-models verify <package>` checks them. Both were loaded and
smoke-tested later the same day; see the paragraph below the table.

| Package                                | Tier        | Source and pinned revision                                                                                 | Files and size                                                                              | Licence     |
| -------------------------------------- | ----------- | ---------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- | ----------- |
| `qwen4-35b-a3b-q8`                     | 32 to 64 GB | `ggml-org/Qwen4-35B-A3B-GGUF` revision `3491e7cd686ae33d406931faf76db98fc6cb9c06`                          | three Q8_0 shards (45.6 GiB) and `mmproj-Qwen4-35B-A3B-Q8_0.gguf` (0.6 GiB)                 | Apache-2.0  |
| `nemotron-3.5-super-vl-120b-a12b-q4-0` | 64 to 96 GB | `ggml-org/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-GGUF` revision `03fd362d2386de0887ed9755f9ea61c8e2b41e81` | `NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-Q4_0.gguf` (67.1 GiB) and its BF16 mmproj (1.6 GiB) | OpenMDW-1.1 |

Why these two: `llama-server` 1.2.0 lists the architectures of both GGUF headers (`qwen4exp` and
`nemotron_h_moe`); `ggml-org` is the llama.cpp maintainers; the first is the chosen text model
at higher precision and adds its vision projector, the second is the newest open 120B-class
vision-language model that fits 96 GB; and both licences are open (OpenMDW-1.1 is not
Apache-2.0). The other candidates at the same tiers were not downloaded: Qwen3.5-122B-A10B is
the same tier but an older Qwen line than Qwen4, Step-3.7-Flash and GLM-5.3-Flash fit only at
1 to 3 bits, and Ling-3.2-air and Mistral-Small-4 have no `ggml-org` GGUF. Both packages were
then loaded once each with `llama-server` 1.2.0 through `local-models eval text-generation
llama-smoke` (four prompts at an 8,192-token context): one peaked at 36.6 GiB and the other at
68.5 GiB resident, with no watchdog stop. The conditions, numbers and limits are on
[the llama.cpp smoke record](../capabilities/text-generation/2026-12-18-tier-packages-llama-smoke.md).

## Retirement: newer supersedes older

**Rule.** A downloaded or listed model retires when a newer release supersedes it in the same
tier and role. Supersession is judged from published facts: the publisher's own newer line
first, otherwise the release date and vendor-published benchmark of a newer same-class model.
Retirement is a judgement about published facts, not a measurement on this host.

| Retired package          | Tier and role    | Source and revision                                                                  | Size                                                        | Licence    | Superseded by                                                                                                                                                                  |
| ------------------------ | ---------------- | ------------------------------------------------------------------------------------ | ----------------------------------------------------------- | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `gpt-oss-120b-mxfp4`     | 64 to 96 GB text | `ggml-org/gpt-oss-120b-GGUF` `f59990363fbbb67f01bce03e5e7bf0929e3e320b` (2025-08-02) | `gpt-oss-120b-MXFP4.gguf` 63,387,346,208 bytes (59.0 GiB)   | Apache-2.0 | Qwen3.5-122B-A10B (2026-02-24, Apache-2.0): the Qwen card's table against GPT-OSS-120B gives MMLU-Pro 86.7 against 80.8, SuperGPQA 67.1 against 54.6, C-Eval 91.9 against 76.2 |
| `glm-4.5-air-ud-q4-k-xl` | 32 to 64 GB text | `unsloth/GLM-4.5-Air-GGUF` `506d64aa8c5cfe9dbbf00bc7a15739438f83204d` (2025-08-05)   | two shards 49,580,287,296 + 18,140,784,576 bytes (63.1 GiB) | MIT        | zai-org's own 2026 line GLM-4.7-Flash (01-19, 31.2B, MIT) and the chosen Qwen4-35B-A3B (12-03, Apache-2.0) at Q8_0 45.6 GiB                                                    |

Both packages moved to the Trash on 2026-12-18 (`local-models-retired-gpt-oss-120b-mxfp4-2026-12-18`
and `local-models-retired-glm-4.5-air-ud-q4-k-xl-2026-12-18`), outside the repository and the
catalog; they are recoverable from there. Neither had been measured nor named by a catalog
entry or consumer. The 2025 candidate rows that the earlier page listed without downloading are
not moved; the 2026 candidate tables above supersede them, and git history keeps the earlier
list.

## Moving scenario experience to an RTX 6000 Pro

The measured experience is on each capability's reference page ("Run it", "Measured on this
host", "Limits and unproved"). What crosses to a CUDA single GPU and what does not, with the
2026 artefacts named:

| Scenario                                 | On this host today                                                                           | On an RTX 6000 Pro (CUDA)                                                                                                                            | Artefact that moves                               |
| ---------------------------------------- | -------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| Text, extraction, judging                | Ollama GGUF or MLX tags; `llama-server` for long context; Qwen4 Q8 and Nemotron GGUF on disk | `llama.cpp` CUDA with the same GGUF (the tier packages included), or vLLM, SGLang or TensorRT-LLM with safetensors; FP8 or NVFP4 on Blackwell        | GGUF and safetensors; Ollama MLX tags do not move |
| Embeddings, reranking                    | Ollama `qwen3-embedding`; Hindsight's MLX runtime; `mmembed` (MLX); `semble` on CPU          | TEI, vLLM or sentence-transformers with Qwen3-VL-Embedding or Reranker; `semble` stays on CPU                                                        | safetensors                                       |
| Vision and OCR                           | `mlx-vlm` (GLM-OCR); Qwen4 through Ollama or `llama.cpp`; the layout SDK on CPU              | GLM-OCR, Qwen3-VL or Nemotron-3.5-Super-VL in vLLM or `llama.cpp`; PaddleOCR-VL and DeepSeek-OCR-2 have CUDA code paths; the layout SDK is unchanged | original checkpoints and GGUF                     |
| Speech recognition, alignment, synthesis | `mlx-audio` conversions                                                                      | original Qwen3-ASR, Qwen3-ForcedAligner and Qwen3-TTS checkpoints; or Cohere transcribe, faster-whisper, NeMo                                        | original checkpoints; MLX conversions do not move |
| Music                                    | ACE-Step on MLX (`ACESTEP_MLX_VAE_CHUNK=512` is MLX-only)                                    | the upstream ACE-Step, stable-audio-3 or SongGeneration code on CUDA                                                                                 | upstream checkpoint                               |
| Image generation                         | `mflux` MLX 4-bit bundles                                                                    | upstream Qwen-Image-2.1, FLUX.2-klein, Z-Image checkpoints in diffusers or ComfyUI; FP8 or NVFP4 on Blackwell                                        | upstream safetensors; MLX bundles do not move     |
| Video generation                         | `ltx-2-mlx` with the MLX q8 weights                                                          | upstream LTX-2.5 weights (int8, NVFP4 published) or Wan2.2-Animate on CUDA                                                                           | upstream weights; MLX bundles do not move         |
| 3D generation                            | not run here                                                                                 | TRELLIS.2 has a native CUDA implementation                                                                                                           | upstream checkpoints                              |
| Time-series and tabular                  | not run here                                                                                 | Chronos-3, TimesFM 3.0, TabPFN 3.5, TabICL v2 run on CUDA or CPU in their own code                                                                   | upstream checkpoints                              |
| Code retrieval                           | `semble` static model on CPU                                                                 | the same on CPU                                                                                                                                      | nothing to move                                   |
| Typed decisions                          | `laya-apple` (Apple runtime)                                                                 | no CUDA path in the catalog; check the upstream checkpoint                                                                                           | unproved                                          |

Practical differences to carry into the move: the RTX card has 96 GB of dedicated VRAM, so
context and batch sizes grow the memory pressure directly and overflow is slow; FP8 and NVFP4
are native on Blackwell; Linux Ollama runs GGUF on CUDA; and the already-measured numbers stay
on this host only, so a model run on the card needs its own measurement before a choice is made
there.

## What to measure next

By the roadmap's rule (how strongly a real project depends on it, times how thin the evidence
is), not by list coverage:

1. The two tier packages now on disk, `qwen4-35b-a3b-q8` (32 to 64 GB) and
   `nemotron-3.5-super-vl-120b-a12b-q4-0` (64 to 96 GB), were smoke-tested on 2026-12-18 with
   `local-models eval text-generation llama-smoke`: four prompts at an 8,192-token context
   ([record](../capabilities/text-generation/2026-12-18-tier-packages-llama-smoke.md)). What remains of them:
   longer context, Qwen4's reasoning modes, and a scored comparison with the Ollama package
   `qwen4:35b-a3b-q4_K_M`. Each further run still happens only when the host's memory rule
   allows a GPU run, with the 32 GiB swap and pressure watchdog.
2. Structured document output: Qwen3-VL-32B (Q8_0 32.4 GiB) or Qwen3-VL-30B-A3B against
   GLM-OCR and Qwen4, because GLM-OCR flattens tables and columns.
3. Audio understanding: Qwen3-Omni-30B-A3B (MLX 8-bit 38.8 GB on the hub) or
   Voxtral-Mini-4B-Realtime-2602 where the measured Qwen2-Audio's Chinese emotion is unusable.
4. Reranking licence: Qwen3-VL-Reranker-8B (Apache-2.0) to replace the non-commercial jina
   reranker for external delivery; the roadmap already names it.
5. Video licence: Wan2.2-Animate-2-14B (Apache-2.0) only if a consumer needs a licence-clean
   video model.
6. Image text: Qwen-Image-2.1 or its Turbo variant, which mflux 0.24.0 already carries.
7. The new omitted scenarios (3D, time-series, tabular, perception, safety) have no consumer;
   none is measured until one appears.

## Unproved

- Of the 2026 candidates only the two tier packages have been loaded on this host, each once
  with four smoke prompts at an 8,192-token context; the largest resident size measured is
  68.5 GiB of the 128 GiB of unified memory, so the 96 GB ceiling on this Mac is not tested.
- Sizes are published file sizes where the sweep read the repository, otherwise estimates from
  published parameter counts; a few GB of error per estimate is expected. Vendor-published
  benchmark figures are the publisher's own and were not re-run here.
- Retirement of `gpt-oss-120b` and `GLM-4.5-Air` is a judgement from published facts, not a
  measurement.
- Licences are as published on the model card; check the card before delivery, in particular
  the entries marked "see card" and OpenMDW-1.1, which is not Apache-2.0. Qwen-Image-2.1 is
  published under a licence the API reports as "other".
- The sweep is bounded by its 95 organisations and 317 search terms; gated repositories are
  named but not enumerated, and a model outside them may exist.
- Throughput, peak memory and quality on this host are unknown for every other 2026 candidate,
  and the smoke runs left their answers unscored. The runtime mapping to an RTX 6000 Pro has
  not been exercised on that hardware.
