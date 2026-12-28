---
subject: local-models:reference:capability:video-generation
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/video-generation/2026-10-12-ltx-original-candidate.md
    - ../../research/capabilities/video-generation/2026-12-09-ltx.md
    - ../../research/capabilities/video-generation/2026-12-24-video-listening-on-mlx-audio-0-6-13.md
---

# Video generation

Make a short video clip from a description or an image. Status in the catalog: `chosen`; chosen `ltx-2-5-q8`, `ltx-2-3-q8`; alternatives none. The catalog entry is `[video-generation]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`ltx-2-5-q8` and `ltx-2-3-q8` make clips with sound: 4 seconds at 768 by 512 in 80 to 110 s,
8 seconds in about 102 s; one 16-second clip with LTX-2.5 took 235 s at 31 GB peak. The two
generations take the same time per step back to back. With LTX-2.3 the same seed reproduced the
same file three times; LTX-2.5 was not checked for this. No consumer uses it: the films'
pictures are drawn by code.

## Measured on this host

Image to video keeps the first frame (PSNR 38.5 and 41.1 dB). The two-stage pipeline takes
413 s and needs `--low-ram`. A local vision judge said yes to 21 of 24 on-topic questions for
LTX-2.3, against 2 of 24 for the wrong clip; for LTX-2.5 it said yes to 16 of 24 (1 of 24 for
the control), and looking at the frames overturned 7 of its "no" answers. Listening to the speaker clip of the LTX-2.3 and LTX-2.5 clips with the recogniser gave the same words on mlx-audio 0.6.13 on 2026-12-24 (`build/evidence/remeasure-20261223/video/`). Evidence: `build/evidence/video/`.

## Run it

`local-models eval video-generation generate`, `judge` (ticket, ltx-2-mlx), `listen`
(ticket, mlx-audio). The script sets `LTX2_VAE_DECODE_BUDGET_GB=16` and stops a clip when
swap reaches 32 GiB or memory pressure reaches level 2.

## Limits and unproved

The LTX-2 community licence requires a commercial licence above 10 million US dollars of
annual revenue; its other terms were not read in full. The ltx-2-mlx environment was rebuilt
at its current path on 2026-12-17; the evaluation was not re-run after the rebuild. Picture
quality between the pipelines is not compared objectively.

## Research

- [2026-10-12-ltx-original-candidate](../../research/capabilities/video-generation/2026-10-12-ltx-original-candidate.md)
- [2026-12-09-ltx](../../research/capabilities/video-generation/2026-12-09-ltx.md)
- [2026-12-24-video-listening-on-mlx-audio-0-6-13](../../research/capabilities/video-generation/2026-12-24-video-listening-on-mlx-audio-0-6-13.md)
