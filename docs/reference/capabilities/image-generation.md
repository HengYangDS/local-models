---
subject: local-models:reference:capability:image-generation
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/image-generation/2026-10-12-qwen-image-candidate.md
    - ../../research/capabilities/image-generation/2026-12-09-image-generation.md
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

## Research

- [2026-10-12-qwen-image-candidate](../../research/capabilities/image-generation/2026-10-12-qwen-image-candidate.md)
- [2026-12-09-image-generation](../../research/capabilities/image-generation/2026-12-09-image-generation.md)
