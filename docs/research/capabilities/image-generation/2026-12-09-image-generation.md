---
subject: local-models:research:image-generation:2026-12-09-image-generation
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/image-generation.md
---

# Image generation: FLUX.2-klein and Z-Image-Turbo (2026-12-09)

This page holds the image-generation measurements of the 2026-12-09 measurement record. It is translated from section 7 of that record, the image-generation subsection. The Chinese original is in git history at docs/records/2026-12-09-测量记录.md.

Two models, the same set of three prompts, 1024×1024, 4-bit weights, mflux 0.24.

| Model           | Weights | Steps | Load  | First image | Each image after | Peak memory | License    |
| --------------- | ------- | ----- | ----- | ----------- | ---------------- | ----------- | ---------- |
| FLUX.2-klein-4B | 4.3 GB  | 4     | 3.2 s | 10.0 s      | 4.7 / 5.1 s      | 4.8 GB      | Apache-2.0 |
| Z-Image-Turbo   | 5.9 GB  | 9     | 9.5 s | 20.6 s      | 15.3 / 14.3 s    | 6.4 GB      | Apache-2.0 |

The first image includes Metal compilation; only the images after it show the steady speed.

Differences in output quality for the same prompts:

| Prompt                                                                       | FLUX.2-klein-4B                                                                                     | Z-Image-Turbo                                                                                                                                      |
| ---------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| MORNING printed on a white porcelain mug                                     | pass: crisp serif lettering, even stroke weight, correct perspective                                | pass: equally clean                                                                                                                                |
| Early-morning Beijing hutong, grey bricks and grey tiles, an old man cycling | fail: produced an English red-brick alley with a cobbled street; every regional feature lost        | pass: grey brick walls, barrel-tile roofs, red-lacquered doors, an old man cycling; the place is right                                             |
| Minimal vertical poster with 「早上好」 ("good morning") in the center       | fail: three plausible-looking fake Chinese characters, and the small text at the bottom is fake too | the main title 「早上好」 is written correctly, vertically, in a semi-cursive (xingkai) brush style; the small text below is still fake characters |

Only Z-Image-Turbo can be used for Chinese writing, and only up to the level of a main title; FLUX.2-klein cannot write a single Chinese character. English is clean on both. On speed, FLUX.2-klein is more than twice as fast, uses 1.6 GB less memory and also loads three times as fast.

Two points differ from what was recorded during the survey stage:

- The original repository `black-forest-labs/FLUX.2-klein-4B` lists 23.7 GB because it stores the same weights twice, as `flux-2-klein-4b.safetensors` and as `transformer/diffusion_pytorch_model.safetensors`. There is in fact no need to download the original repository: the mflux community has pre-quantized 4-bit versions; FLUX needs only 4.3 GB and Z-Image-Turbo only 5.9 GB, both Apache-2.0.
- The earlier note "the download stalls at 4.3 MB" was rate limiting on the original repository's large files, not a problem with the repository itself. After switching to the community 4-bit version, 4.6 GB downloaded in three minutes.

Usage: run mflux directly with `uvx --from mflux`, with no install needed; pointing `--model` at a local directory makes it fully offline. One more trap: a `struct.py` left in `/tmp` by another session shadowed the standard-library module of the same name, and mflux failed with a circular import when importing PIL; it ran only after moving to a clean directory.
