---
subject: local-models:reference:capability:image-generation
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/image-generation/candidates.md
    - ../../research/capabilities/image-generation/image-generation.md
---

# Image generation

Draw an image from a description. Status in the catalog: `chosen`; chosen `flux2-klein-4b-q4`, `z-image-turbo-q4`; alternatives none. The catalog entry is `[image-generation]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`flux2-klein-4b-q4` for speed (4.7 to 5.1 s an image at 1024 by 1024, after a first image of
10.0 s that includes Metal compilation) and `z-image-turbo-q4` when the image must carry Chinese
text (14.3 to 15.3 s, after a first image of 20.6 s); both Apache-2.0, through mflux.
rethinking-work uses them for covers and illustrations.

## Measured on this host

Three prompts each, 4-bit weights, peak memory 4.8 and 6.4 GB. Evidence:
`build/evidence/img/`.

## Run it

`local-models eval image-generation generate` (ticket, mflux).

## Limits and unproved

The first image includes Metal compilation (10.0 s for FLUX.2-klein and 20.6 s for
Z-Image-Turbo); only the images after it show the steady speed. Image quality was recorded only
as pass/fail judgements on these prompts, not as a metric: FLUX.2-klein lost the regional
features of the Beijing hutong prompt and drew an English red-brick alley with a cobbled
street, while Z-Image-Turbo kept the place. With Chinese, Z-Image-Turbo wrote only the main
title correctly and the smaller text was fake characters, and FLUX.2-klein wrote no readable
Chinese; English lettering was clean on both. Only the mflux 4-bit conversions were measured.

## Research

- [candidates](../../research/capabilities/image-generation/candidates.md)
- [Image generation: FLUX.2-klein and Z-Image-Turbo (2026-12-09)](../../research/capabilities/image-generation/image-generation.md)
