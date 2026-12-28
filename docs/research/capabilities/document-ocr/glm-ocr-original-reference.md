---
subject: local-models:research:document-ocr:glm-ocr-original-reference
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/document-ocr.md
---

# GLM-OCR original checkpoint: one reference recognition (2026-10-12)

This page records the single recognised output of the original `zai-org/GLM-OCR` checkpoint
through an unmodified Transformers and MPS path on 2026-10-12. It was absorbed from
the earlier local evaluation repository on 2026-12-17; its evidence is under
`build/evidence/local-ai-evals/`.

## Source

Revision `2e85a62840ccac27daa451df36c736c4636b8628`, MIT, original BF16 weights. The nine
metadata files and the BF16 weight hash were verified. All 510 inference-used reference
tensor names, shapes and dtypes matched, 347 of them visual; sixteen source-only layer-16 MTP
tensors are excluded by the original reference decoder and were not exercised. The image-first
`Text Recognition:` prompt rendered to 311 prompt tokens and 299 image placeholders.

## Result

One literal PNG returned `ALPHA-17`, a blank line and `Observation fixture`, ending on the
original EOS token 59253. The literal oracle permits blank-line omission and found zero
character errors against 28 reference characters. Generation took about 3.69 seconds and the
complete owned child about 16.55 seconds; these are single observations, not latency or a
ranking. The sampled physical-footprint maximum was about 3.36 GiB with no eight-GiB stopping
breach.

An earlier declaration of 12 GiB ended in a native global-headroom abort; the concurrent cause
of the change in available memory was not attributed. Evidence:
`build/evidence/local-ai-evals/20261012T1025-glm-original-reference-resume/` (completed
recognition), `build/evidence/local-ai-evals/20261012T1023-glm-original-reference-recognition/`
(the abort), `build/evidence/local-ai-evals/20261012T0942-native-ocr-and-asr-decision/` and
`build/evidence/local-ai-evals/20261008T120409-specialist-native-trees/` (source, supply and
decision).

## Limits

One PNG and one prompt. Corpus breadth, repeatability, cross-backend numerics,
Chinese/table/formula quality, the full PP-DocLayoutV3 layout pipeline, the MLX-VLM and shared
Ollama paths, and consumer or default admission all stayed held. The runtime was the existing
official Transformers 5.19.0 and Torch 2.14.1 reference path, because the original checkpoint
processor needed Torch and Torchvision; no vendor patch was made. The host's chosen OCR path
and its 2026-12-09 measurements are on the
[reference page](../../../reference/capabilities/document-ocr.md).
