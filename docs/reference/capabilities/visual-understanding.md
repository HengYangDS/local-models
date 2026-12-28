---
subject: local-models:reference:capability:visual-understanding
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/visual-understanding/video-understanding.md
    - ../../research/capabilities/text-generation/generation-shortlist.md
---

# Visual understanding

Answer questions about images and sampled video frames. Status in the catalog: `chosen`; chosen `qwen4-35b-a3b`; alternatives none. The catalog entry is `[visual-understanding]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

The same `qwen4-35b-a3b` reads images and sampled video frames, with a 0.9 GB vision
projector beside the text weights; no second model is kept for vision.

## Measured on this host

- Frames sampled by the caller: direction and order questions on two self-made clips both
  right.
- Native video through llama.cpp 1.1.1 (`--video-fps 1 --media-path <dir>`): both right; a
  12-second clip at 1 fps takes 10,711 tokens, so a 32K context holds about 38 seconds.
  Evidence: `build/evidence/vid/`, `build/evidence/loose/video_native2.out`.

## Run it

Ollama chat with `images` for still images; `llama-server --video-fps 1 --media-path <dir>`
for native video. There is no evaluation script: the record is one probe.

## Limits and unproved

Two self-made clips are a probe, not a benchmark. Layout reading of documents is
[document OCR](document-ocr.md).

## Research

- [Video understanding: sampled frames and native video input (2026-12-09)](../../research/capabilities/visual-understanding/video-understanding.md)
- [Generation and visual-understanding shortlist: Qwen3.8-27B (2026-10-12)](../../research/capabilities/text-generation/generation-shortlist.md)
