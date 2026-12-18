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

On 2026-12-18 the owner asked whether the local-model survey was comprehensive and widened its
memory envelope from 32 GB to 96 GB of device memory: what runs smoothly on this host, and what a
single RTX 6000 Pro card (96 GB, CUDA) can run when the scenario experience moves to that
deployment. This page is the survey that answers it.

Nothing new was measured on this host for this page. Every number from this host is quoted from
the capability reference pages and their dated research; every other figure is a public figure
that a measurement here would have to confirm. No chosen model changes.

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
2. **Scenarios outside the catalog.** The catalog lists 26 capabilities (16 chosen, 2 untested,
   8 omitted). Whole jobs have no entry: speech-to-speech, speech translation, image perception
   (detection, segmentation, depth), video editing and lip-sync, 3D generation, time-series
   forecasting and tabular prediction. Speaker diarization is already inside
   `voice-activity-detection`, and judging by a dedicated reward model is inside
   `instruction-extraction` and `text-classification`, where the general model was measured.
3. **Deployment axis.** All runtime experience is Mac-only: MLX conversions, Ollama MLX tags,
   `mflux`, `ltx-2-mlx`, `mlx-audio`, `mlx-vlm`, and the Apple runtime `laya-apple`. The survey
   never recorded which artefact, format and licence cross to a CUDA single GPU.

## How device memory is estimated

- **Weights.** Total parameters × bytes per parameter, plus about 10% for embedding and output
  layers and scales. At two significant figures, 1B parameters need about 2.2 GB at BF16, about
  1.1 GB at FP8 or Q8, about 0.8 GB at Q6, and about 0.6 GB at Q4, MXFP4 or NVFP4. A mixture-of-
  experts model is sized by its total parameters, because every expert must be resident unless it
  is offloaded to system memory; its active parameters set its speed.
- **Context.** The KV cache grows with the context. Dense 70B-class models with grouped-query
  attention need roughly 10 GB for a 32K context at 16-bit KV; hybrid or linear-attention models
  need far less (Qwen4 measured about 5 GB at 256K). KV quantisation cuts this by half or more.
- **Media models** add text encoders, VAEs and tile or frame buffers, so peak memory is higher
  than the weights.
- **Tiers.** At most 32 GB (what the earlier survey measured), 32 to 64 GB, and 64 to 96 GB.
- On this Mac the GPU shares 128 GiB of unified memory, and no working set above 32 GB has been
  loaded here. On an RTX 6000 Pro the 96 GB is dedicated VRAM with no swap: what overflows
  spills to host memory over PCIe and runs slowly.

Sizes below are this estimate from published parameter counts, rounded; they are not
measurements.

## Scenario map

The catalog's 26 entries all stay. The new entries below are `omitted`, because none has a
consumer; they exist so the catalog lists every surveyed job once.

| New catalog entry         | Effect                                                         | Reason                                                                                                          |
| ------------------------- | -------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| `speech-to-speech`        | Converse by speech, answering a spoken turn with speech.       | No consumer holds a spoken conversation; recognition, the text model and synthesis compose for a recorded turn. |
| `speech-translation`      | Turn speech in one language into text or speech in another.    | No consumer translates speech; the recognition–text–synthesis chain covers a recorded clip.                     |
| `image-perception`        | Detect, segment or measure objects, depth or pose in an image. | No consumer needs pixel-level measurement; questions about images go to visual understanding.                   |
| `video-editing`           | Edit, extend or lip-sync an existing video clip.               | The films' visuals are drawn by code; a real editing consumer reopens it.                                       |
| `3d-generation`           | Generate a 3D mesh or scene from text or an image.             | No consumer needs 3D assets.                                                                                    |
| `time-series-forecasting` | Forecast the next values of a numeric series from its past.    | No consumer forecasts a series with a learned model yet.                                                        |
| `tabular-prediction`      | Classify or score rows of a table.                             | No consumer predicts from rows of a table with a learned model.                                                 |

Out of scope for the same reason: robot control with vision-language-action models (no robot on
this host), and training or fine-tuning (this survey is inference only).

## Candidates by scenario at most 96 GB

One table per family. "Fit" is the quantisation and weight memory that stays at or below 96 GB
(most rows also fit 32 GB; the tiers are summed up in the next section). Licence is as published
on the model card.

### Text generation, reasoning and tools (chosen: `qwen4-35b-a3b`)

| Model                                       | Parameters (active) | Fit at most 96 GB                                            | Licence                           |
| ------------------------------------------- | ------------------- | ------------------------------------------------------------ | --------------------------------- |
| `openai/gpt-oss-120b`                       | 117B (5.1B)         | native MXFP4, about 63 GB                                    | Apache-2.0                        |
| `zai-org/GLM-4.5-Air`                       | 106B (12B)          | Q4, about 62 to 66 GB                                        | MIT                               |
| `meta-llama/Llama-4-Scout`                  | 109B (17B)          | Q4, about 62 to 67 GB                                        | Llama 4 Community Licence         |
| `tencent/Hunyuan-A13B`                      | 80B (13B)           | Q4, about 46 to 50 GB                                        | Tencent Hunyuan Community Licence |
| `Qwen/Qwen3-235B-A22B`                      | 235B (22B)          | only Q2 to Q3, about 72 to 115 GB                            | Apache-2.0                        |
| `Qwen/Qwen2.5-72B-Instruct`                 | 72B dense           | Q4 about 42 GB; Q8 about 78 GB                               | Apache-2.0                        |
| `meta-llama/Llama-3.3-70B-Instruct`         | 70B dense           | Q4 about 42 GB; Q8 about 78 GB                               | Llama 3.3 Community Licence       |
| `deepseek-ai/DeepSeek-R1-Distill-Llama-70B` | 70B dense           | Q4 about 42 GB                                               | MIT                               |
| `ByteDance-Seed/Seed-OSS-36B`               | 36B dense           | Q8 about 40 GB; BF16 about 80 GB                             | Apache-2.0                        |
| `Qwen/Qwen3-32B`, `Qwen/Qwen3-30B-A3B`      | 32B dense; 30B (3B) | Q4 about 18 to 20 GB; Q8 about 35 GB; BF16 about 61 to 66 GB | Apache-2.0                        |
| `google/gemma-3-27b-it`                     | 27B dense           | Q4 about 17 GB; BF16 about 60 GB                             | Gemma Terms of Use                |

### Code generation and completion (omitted)

| Model                             | Parameters | Fit at most 96 GB | Licence    |
| --------------------------------- | ---------- | ----------------- | ---------- |
| `Qwen/Qwen3-Coder-30B-A3B`        | 30B (3B)   | Q4 about 18 GB    | Apache-2.0 |
| `Qwen/Qwen2.5-Coder-32B-Instruct` | 32B dense  | Q4 about 20 GB    | Apache-2.0 |
| `mistralai/Devstral-Small-24B`    | 24B dense  | Q4 about 15 GB    | Apache-2.0 |
| `gpt-oss-120b`, `GLM-4.5-Air`     | above      | above             | above      |

The omission stands: no consumer produces code with a model on this host. `Qwen3-Coder-480B`
does not fit at a usable width.

### Translation (omitted)

| Model                                          | Parameters | Fit at most 96 GB | Licence                           |
| ---------------------------------------------- | ---------- | ----------------- | --------------------------------- |
| `tencent/Hunyuan-MT-7B`                        | 7B         | BF16 about 16 GB  | Tencent Hunyuan Community Licence |
| `Qwen/Qwen3-32B` or a general model in context | 32B        | Q4 about 20 GB    | Apache-2.0                        |
| `facebook/nllb-200-3.3B`                       | 3.3B       | BF16 about 7 GB   | CC-BY-NC-4.0                      |
| `facebook/seamless-m4t-v2-large`               | 2.3B       | BF16 about 5 GB   | CC-BY-NC-4.0                      |

The omission stands: a whole book translates in the general model's context and was measured
well.

### Vision-language understanding, including video (chosen: `qwen4-35b-a3b`)

| Model                      | Parameters | Fit at most 96 GB                    | Licence                   |
| -------------------------- | ---------- | ------------------------------------ | ------------------------- |
| `Qwen/Qwen3-VL-32B`        | 32B dense  | Q4 about 20 GB; BF16 about 66 GB     | Apache-2.0                |
| `Qwen/Qwen3-VL-30B-A3B`    | 30B (3B)   | Q4 about 18 GB; BF16 about 61 GB     | Apache-2.0                |
| `Qwen/Qwen2.5-VL-72B`      | 72B dense  | Q4 about 44 to 50 GB; Q8 about 78 GB | Apache-2.0                |
| `OpenGVLab/InternVL3-78B`  | 78B dense  | Q4 about 46 GB; Q8 about 82 GB       | Apache-2.0 (published)    |
| `meta-llama/Llama-4-Scout` | 109B (17B) | Q4 about 62 to 67 GB                 | Llama 4 Community Licence |

The Qwen3-VL family also does grounding and video understanding. At 96 GB a 32B model runs at
BF16; the 72B class runs at Q4 to Q8 with a shorter context.

### Audio understanding and omni (chosen: `qwen2-audio-7b`)

| Model                         | Parameters | Fit at most 96 GB                | Licence    |
| ----------------------------- | ---------- | -------------------------------- | ---------- |
| `Qwen/Qwen3-Omni-30B-A3B`     | 30B (3B)   | Q4 about 19 GB; BF16 about 61 GB | Apache-2.0 |
| `Qwen/Qwen2.5-Omni-7B`        | 7B         | BF16 about 16 GB                 | Apache-2.0 |
| `mistralai/Voxtral-Small-24B` | 24B        | Q4 about 15 GB; BF16 about 50 GB | Apache-2.0 |
| `mistralai/Voxtral-Mini-3B`   | 3B         | BF16 about 7 GB                  | Apache-2.0 |
| `kyutai/moshiko-pytorch-bf16` | 7B         | BF16 about 16 GB                 | CC-BY-4.0  |

Omni and Voxtral listen to audio and video and answer in text; Moshi is a full-duplex speech
model. The measured `qwen2-audio-7b` is weak at Chinese emotion, so this row is the first place
a larger model would be measured if a consumer needs it. The survey noted no MLX implementation
of Qwen2.5-Omni on this host; CUDA runs them with vLLM.

### Speech recognition, alignment and streaming (chosen: `qwen3-asr-1-7b`)

| Model                           | Parameters | Licence   | Note                                       |
| ------------------------------- | ---------- | --------- | ------------------------------------------ |
| `openai/whisper-large-v3-turbo` | 0.81B      | MIT       | MLX and CUDA; translation to English       |
| `nvidia/parakeet-tdt-0.6b-v3`   | 0.6B       | CC-BY-4.0 | CUDA (NeMo); European languages            |
| `nvidia/canary-qwen-2.5b`       | 2.5B       | CC-BY-4.0 | CUDA; English                              |
| `FunAudioLLM/SenseVoiceSmall`   | small      | see card  | alternative named in the 2026-12-09 survey |

All fit well under 32 GB; the 96 GB envelope adds nothing to this scenario. Streaming
recognition keeps its untested model, and the whisper, parakeet and Voxtral rows are the
alternatives if it is measured.

### Speech synthesis and voice cloning (chosen: `qwen3-tts-1-7b`)

| Model                           | Parameters | Licence                |
| ------------------------------- | ---------- | ---------------------- |
| `FunAudioLLM/CosyVoice2-0.5B`   | 0.5B       | Apache-2.0             |
| `sesame/csm-1b`                 | 1B         | Apache-2.0             |
| `nari-labs/Dia-1.6B`            | 1.6B       | Apache-2.0             |
| `Zyphra/Zonos-v0.1-transformer` | 1.6B       | Apache-2.0             |
| `hexgrad/Kokoro-82M`            | 82M        | Apache-2.0             |
| Coqui XTTS-v2                   | 0.47B      | non-commercial licence |

All fit under 32 GB; the tier adds nothing here.

### Music and sound (chosen: `ace-step-1-5`)

| Model                               | Parameters | Licence                        | Scenario                                                |
| ----------------------------------- | ---------- | ------------------------------ | ------------------------------------------------------- |
| YuE                                 | 7B         | Apache-2.0                     | song with sung lyrics                                   |
| DiffRhythm                          | 1.1B       | Apache-2.0                     | full song                                               |
| `declare-lab/TangoFlux`             | 515M       | Apache-2.0                     | text-to-audio                                           |
| `stabilityai/stable-audio-open-1.0` | 1.2B       | Stability AI Community Licence | music and sound effects                                 |
| `facebook/musicgen-large`           | 3.3B       | CC-BY-NC-4.0                   | music (non-commercial)                                  |
| `facebook/audiogen-medium`          | 1.5B       | CC-BY-NC-4.0                   | sound effects (omitted)                                 |
| Demucs v4, BS-RoFormer              | small      | MIT / see card                 | source separation (omitted)                             |
| DeepFilterNet3, Silero VAD          | tiny       | MIT                            | denoise and speech detection (omitted)                  |
| pyannote 3.1, NeMo Sortformer       | small      | see card / NVIDIA licence      | speaker diarization (inside `voice-activity-detection`) |

### Image generation and editing (chosen: `flux2-klein-4b-q4`, `z-image-turbo-q4`)

| Model                                    | Parameters  | Fit at most 96 GB                | Licence                           |
| ---------------------------------------- | ----------- | -------------------------------- | --------------------------------- |
| `Qwen/Qwen-Image`                        | 20B         | BF16 about 40 GB; Q4 about 12 GB | Apache-2.0                        |
| `black-forest-labs/FLUX.1-dev`           | 12B         | BF16 about 24 GB                 | non-commercial licence            |
| `black-forest-labs/FLUX.1-schnell`       | 12B         | BF16 about 24 GB                 | Apache-2.0                        |
| `HiDream-ai/HiDream-I1`                  | 17B         | BF16 about 34 GB                 | MIT                               |
| `Tencent-Hunyuan/HunyuanImage-2.1`       | 17B MoE     | BF16 about 36 GB                 | Tencent Hunyuan Community Licence |
| `stabilityai/stable-diffusion-3.5-large` | 8B          | BF16 about 16 GB                 | Stability AI Community Licence    |
| `NVIDIA/Sana`                            | 4.8B        | BF16 about 10 GB                 | Apache-2.0                        |
| `black-forest-labs/FLUX.1-Kontext-dev`   | 12B         | BF16 about 24 GB                 | non-commercial licence            |
| `Qwen/Qwen-Image-Edit`                   | 20B         | BF16 about 40 GB                 | Apache-2.0                        |
| Real-ESRGAN, SeedVR2, SUPIR              | small to 4B | 96 GB covers all                 | see cards                         |

The 96 GB envelope lets the 12 to 20B models run at BF16 and larger canvases; editing and
upscaling stay omitted (`image-editing`).

### Video generation, editing and avatars (chosen: `ltx-2-5-q8`, `ltx-2-3-q8`)

| Model                                                 | Parameters   | Licence                           | Note                                                          |
| ----------------------------------------------------- | ------------ | --------------------------------- | ------------------------------------------------------------- |
| Wan 2.2 T2V-A14B, I2V-A14B                            | 14B (MoE)    | Apache-2.0                        | fits at 96 GB at quantised weights; licence-clean alternative |
| Wan 2.2 TI2V-5B                                       | 5B           | Apache-2.0                        | official weights 34 GB; noted 2026-12-09 as low value         |
| Wan 2.1 T2V-14B, I2V-14B, 1.3B                        | 14B / 1.3B   | Apache-2.0                        | the earlier generation                                        |
| HunyuanVideo 13B, I2V                                 | 13B          | Tencent Hunyuan Community Licence | strong open video model                                       |
| FramePack                                             | 13B          | Apache-2.0                        | long clips in low memory                                      |
| SkyReels-V2                                           | 1.3B, 14B    | Apache-2.0                        | long video                                                    |
| CogVideoX-5B, Mochi-1 10B, Open-Sora 2.0 11B          | 5 to 11B     | Apache-2.0                        | smaller open models                                           |
| VACE 14B, Wan2.1-FLF2V                                | 14B          | Apache-2.0                        | video editing (omitted)                                       |
| HunyuanVideo-Avatar, Wan2.1-S2V, LatentSync, MuseTalk | small to 14B | see cards                         | lip-sync avatars (omitted)                                    |

Nothing here was run on this host; the measured LTX-2.3 and 2.5 peaks stay the only video
numbers (LTX-2.5 at 16 seconds peaked at 31 GB). The 96 GB tier lets a 13 to 14B video model
run at BF16 or 8-bit, where the LTX measurements here already needed quantised weights.

### 3D generation (omitted)

Hunyuan3D 2.1 (Tencent Hunyuan Community Licence), TRELLIS (MIT), TripoSG, InstantMesh and
Stable Fast 3D all fit under 96 GB at quantised weights; none was run here and no consumer
needs 3D assets.

### Retrieval: embedding, reranking, code retrieval

| Model                                        | Parameters   | Status here                                            | Licence          |
| -------------------------------------------- | ------------ | ------------------------------------------------------ | ---------------- |
| `Qwen/Qwen3-Embedding-8B`, `0.6B`            | 8B, 0.6B     | chosen, measured                                       | Apache-2.0       |
| harrier-oss-v1-27b                           | 27B          | public, named in the shortlist                         | MIT              |
| KaLM-Embedding-Gemma3-12B                    | 12B          | public, named in the shortlist                         | Tencent licence  |
| `BAAI/bge-m3`, `gte-Qwen2-7B`, e5-mistral-7B | 0.6 to 7B    | public                                                 | MIT / Apache-2.0 |
| `Qwen/Qwen3-Reranker-8B`, `4B`, `0.6B`       | 8B, 4B, 0.6B | public; roadmap names it as the commercial alternative | Apache-2.0       |
| `BAAI/bge-reranker-v2-m3`                    | 0.6B         | public                                                 | MIT              |
| jina reranker v2 / v3.5                      | 1.1B         | v3.5 chosen (non-commercial)                           | CC-BY-NC-4.0     |
| EmbeddingGemma 2, SigLIP 2, BGE-VL, CLAP     | 0.3 to 7B    | EmbeddingGemma 2 chosen, measured                      | see cards        |
| blink-code-16M, potion-code-16M              | 16M          | blink chosen, measured                                 | see cards        |
| jina-code-embeddings 0.5B / 1.5B             | 0.5 to 1.5B  | public                                                 | CC-BY-NC-4.0     |

The 27B embedder fits at Q8 (about 28 GB); the rest were already under 32 GB.

### Time-series forecasting and tabular prediction (new, omitted)

| Model                     | Size       | Licence    | Scenario    |
| ------------------------- | ---------- | ---------- | ----------- |
| TimesFM 2.0               | 200M       | Apache-2.0 | forecasting |
| Chronos-Bolt (up to base) | 9M to 205M | Apache-2.0 | forecasting |
| Moirai 2.0                | small MoE  | Apache-2.0 | forecasting |
| Granite TimeSeries TTM    | 1M to 47M  | Apache-2.0 | forecasting |
| TabPFN v2, TabICL         | about 100M | see cards  | tabular     |

These need well under 1 GB and run on CPU; they are listed because the survey had no row for
the scenario, not because 96 GB changes anything. No consumer on this host has asked for one.

### Safety filtering and judging (safety-filtering omitted)

| Model                               | Parameters | Licence            | Note                                              |
| ----------------------------------- | ---------- | ------------------ | ------------------------------------------------- |
| Llama Guard 4 12B, Llama Guard 3 8B | 12B, 8B    | Llama licence      | input/output screening                            |
| ShieldGemma 2                       | 4B, 27B    | Gemma Terms of Use | screening                                         |
| Granite Guardian 3.x                | 2B to 8B   | Apache-2.0         | screening                                         |
| Qwen3Guard 0.6B to 8B               | 0.6B to 8B | Apache-2.0         | screening                                         |
| Prompt Guard 2                      | 86M, 22M   | Llama licence      | prompt-injection classifier                       |
| Prometheus 2 7B, 8x7B               | 7B, 47B    | Apache-2.0         | rubric-based judge (general model already judged) |

All fit under 32 GB; the omission stands.

## What the 32 to 96 GB tiers add

- **32 to 64 GB.** 70B-class dense text models at Q4 (about 42 GB); `gpt-oss-120b` at its
  native MXFP4 (about 63 GB); `Qwen2.5-VL-72B` and `InternVL3-78B` at Q4 (about 44 to 50 GB);
  `Qwen-Image` and `Qwen-Image-Edit` at BF16 (about 40 GB); `Seed-OSS-36B` at Q8 (about
  40 GB); 13 to 14B video models at quantised weights.
- **64 to 96 GB.** 70B-class dense models at Q8 (about 78 GB, leaving about 18 GB for KV and
  activations); 100 to 117B MoE text and vision models at Q4 to Q6 (`GLM-4.5-Air` and
  `Llama-4-Scout` are about 62 to 67 GB at Q4); 30B-class dense text, vision and omni models
  at BF16 (about 61 to 66 GB); `Qwen3-235B-A22B` only at 2 to 3 bit (about 72 to 115 GB);
  14B-class video models at 8-bit or BF16 and higher resolution; a longer KV cache on 70B
  dense models.

The tiers add capacity, not new scenarios: every job in the map already has a measured model at
32 GB or less, and the larger models are challengers, not gaps. The 27B embedder at Q8 is the
only one of the named candidates that already fits under 32 GB.

## Moving scenario experience to an RTX 6000 Pro

The measured experience is on each capability's reference page ("Run it", "Measured on this
host", "Limits and unproved"). What crosses to a CUDA single GPU and what does not:

| Scenario                                 | On this host today                                                                  | On an RTX 6000 Pro (CUDA)                                                                                                       | Artefact that moves                               |
| ---------------------------------------- | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| Text, extraction, judging                | Ollama GGUF or MLX tags; `llama-server` for long context                            | `llama.cpp` CUDA with the same GGUF, or vLLM, SGLang or TensorRT-LLM with the original safetensors                              | GGUF and safetensors; Ollama MLX tags do not move |
| Embeddings, reranking                    | Ollama `qwen3-embedding`; Hindsight's MLX runtime; `mmembed` (MLX); `semble` on CPU | TEI, vLLM or sentence-transformers with the original checkpoints; `semble` stays on CPU                                         | safetensors                                       |
| Vision and OCR                           | `mlx-vlm` (GLM-OCR); Qwen4 through Ollama or `llama.cpp`; the layout SDK on CPU     | GLM-OCR and Qwen3-VL or Qwen2.5-VL checkpoints in vLLM; the layout SDK is unchanged                                             | original safetensors of GLM-OCR and the VLMs      |
| Speech recognition, alignment, synthesis | `mlx-audio` conversions                                                             | original Qwen3-ASR, Qwen3-ForcedAligner and Qwen3-TTS checkpoints in their own or Hugging Face code; or faster-whisper and NeMo | original checkpoints; MLX conversions do not move |
| Music                                    | ACE-Step on MLX (`ACESTEP_MLX_VAE_CHUNK=512` is MLX-only)                           | the upstream ACE-Step code on CUDA                                                                                              | upstream checkpoint                               |
| Image generation                         | `mflux` MLX 4-bit bundles                                                           | upstream FLUX and Z-Image checkpoints in diffusers or ComfyUI; FP8 or NVFP4 on Blackwell                                        | upstream safetensors; MLX bundles do not move     |
| Video generation                         | `ltx-2-mlx` with the MLX q8 weights                                                 | upstream LTX-2 weights on CUDA                                                                                                  | upstream weights; MLX bundles do not move         |
| Code retrieval                           | `semble` static model on CPU                                                        | the same on CPU                                                                                                                 | nothing to move                                   |
| Typed decisions                          | `laya-apple` (Apple runtime)                                                        | no CUDA path in the catalog; check the upstream checkpoint                                                                      | unproved                                          |

Practical differences to carry into the move: the RTX card has 96 GB of dedicated VRAM, so
context and batch sizes grow the memory pressure directly and overflow is slow; FP8 and NVFP4
are native on Blackwell; Linux Ollama runs GGUF on CUDA; and the already-measured numbers stay
on this host only, so a model run on the card needs its own measurement before a choice is
made there.

## What to measure next

By the roadmap's rule (how strongly a real project depends on it, times how thin the evidence
is), not by list coverage:

1. The 32 to 64 GB text tier: `gpt-oss-120b` (Apache-2.0) and `GLM-4.5-Air` (MIT) are the
   direct challengers to `qwen4-35b-a3b` if a consumer wants more reasoning or knowledge.
2. Structured document output: `Qwen3-VL-32B` or `Qwen2.5-VL-72B` against GLM-OCR and Qwen4,
   because GLM-OCR flattens tables and columns.
3. Audio understanding: `Qwen3-Omni-30B-A3B` or Voxtral where the measured Qwen2-Audio's Chinese
   emotion is unusable.
4. Reranking licence: `Qwen3-Reranker-8B` to replace the non-commercial jina reranker for
   external delivery; the roadmap already names it.
5. Video licence: Wan 2.2 (Apache-2.0) only if a consumer needs a licence-clean video model.
6. Image text: Qwen-Image, whose 2026-10-12 candidate remained unmeasured.
7. The new omitted scenarios have no consumer; none is measured until one appears.

## Unproved

- The 96 GB ceiling on this Mac is unmeasured: no model over 32 GB has been loaded here.
- All candidate sizes are estimates from public parameter counts, not measurements, and were
  not re-checked against the model cards on the survey date; a few GB of error per row is
  expected. Licences are stated as published; check the model card before delivery.
- Throughput, peak memory and quality of every candidate on this host are unknown. Numbers
  from this host are comparable only when run back to back in one ticket.
- The runtime mapping to an RTX 6000 Pro has not been exercised on that hardware.
- The candidate list is a shortlist of strong open-weight models per scenario known at the
  survey date; it is not every release.
