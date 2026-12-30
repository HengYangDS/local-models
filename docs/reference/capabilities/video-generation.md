---
subject: local-models:reference:capability:video-generation
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/video-generation/candidates.md
    - ../../research/capabilities/video-generation/ltx.md
    - ../../research/capabilities/video-generation/video-listening-on-mlx-audio-0-6-13.md
    - ../../research/capabilities/video-generation/ltx-after-rebuild.md
---

# Video generation

Make a short video clip from a description or an image. Status in the catalog: `chosen`; chosen `ltx-2-5-q8`, `ltx-2-3-q8`; alternatives none. The catalog entry is `[video-generation]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`ltx-2-5-q8` and `ltx-2-3-q8` make clips with sound: 4 seconds at 768 by 512 in 80 to 110 s,
8 seconds in about 102 s; one 16-second clip with LTX-2.5 took 235 s at 31 GB peak. The two
generations take the same time per step back to back. With LTX-2.3 the same seed reproduced the
same file three times in the 2026-12-09 batch; LTX-2.5 was not checked for this. In the
2026-12-29 re-run on the rebuilt environment, LTX-2.3 made the 4-second clips in 51.4 to 94.7 s
and the 1280×704 clip in 144.0 s, at 25.7 and 28.0 GB peak, and the repeated clip matched the
first by sha256; LTX-2.5 made the 4-second clips in 55.0 to 89.3 s and the 1280×704 clip in
151.8 s, at 25.8 and 28.0 GB peak, and its repeat also matched by sha256; each in its own
ticket, one 8-second `ocean` clip took 95.8 s with LTX-2.3 and another took 98.4 s with
LTX-2.5, and a 16-second clip with LTX-2.5 took 253.9 s at 31.1 GB peak. No consumer uses
it: the films' pictures are drawn by code.

## Measured on this host

Image to video keeps the first frame (PSNR 38.5 and 41.1 dB, on 2026-12-09 and again on
2026-12-30). On 2026-12-30 the two-stage pipeline with LTX-2.5 ran without `--low-ram` in
ticket 10682 (247.6 s, 31.9 GB) and with it in ticket 60620 (363.5 s, 23.9 GB); a separate
2026-12-09 run with `--low-ram` took 413 s, and one without it was stopped for memory
pressure at 20.2 s. A local vision
judge said yes to 21 of 24 on-topic questions for
LTX-2.3, against 2 of 24 for the wrong clip; for LTX-2.5 it said yes to 16 of 24 (1 of 24 for
the control), and looking at the frames overturned 7 of its "no" answers. Listening to the speaker clip of the LTX-2.3 and LTX-2.5 clips with the recogniser gave the same words on mlx-audio 0.6.13 on 2026-12-24 (`build/evidence/remeasure-20261223/video/`). In the 2026-12-29 re-run the judge answered yes to 19 of 24 on-topic questions for LTX-2.3 (2 of 24 for the control) and 16 of 24 for LTX-2.5 (1 of 24 for the control), and the recogniser transcribed the speaker clip's sentence word for word for both models; on 2026-12-30 a visual check of those tiles overturned the ocean, ocean-repeat, ocean-hd and sign "no" answers and kept the dog's fur colour as a strict call. On 2026-12-30 the judge also answered the `ocean` questions on the 8-second, 16-second and 2026-12-30 clips (1 to 3 of 3 "yes", no control clip), and a look at their four-frame tiles showed waves, a sandy beach and warm golden light in all seven. Evidence: `build/evidence/video/`.

## Run it

`local-models eval video-generation generate`, `judge` (ticket, ltx-2-mlx), `listen`
(ticket, mlx-audio). The script sets `LTX2_VAE_DECODE_BUDGET_GB=16` and stops a clip when
swap reaches 32 GiB or memory pressure reaches level 2.

## Limits and unproved

The LTX-2 community licence requires a commercial licence above 10 million US dollars of
annual revenue; its other terms were not read in full. The ltx-2-mlx environment was rebuilt
at its current path on 2026-12-17; `generate`, the judge and the listening step were re-run on
2026-12-29 with LTX-2.3 and LTX-2.5, with one 8-second `ocean` clip for each model and one
16-second clip for LTX-2.5 (all succeeded;
[research](../../research/capabilities/video-generation/ltx-after-rebuild.md)). On 2026-12-30
the image-to-video, two-stage and low-RAM checks were re-run and the judge's tiles were looked
at by eye (same research page). The 8- and 16-second clips and the 2026-12-30 image-to-video
and two-stage clips hold only the `ocean` prompt, which has no speech, so they were not
listened to; the judge on them had no control clip, and the visual check is one reader's
judgement, not a metric. Picture quality between the pipelines is not compared objectively.

## Research

- [candidates](../../research/capabilities/video-generation/candidates.md)
- [Video generation: LTX-2.3 and LTX-2.5 (2026-12-09)](../../research/capabilities/video-generation/ltx.md)
- [Video listening on mlx-audio 0.6.13 (2026-12-24)](../../research/capabilities/video-generation/video-listening-on-mlx-audio-0-6-13.md)
- [Video generation on the rebuilt ltx-2-mlx environment (2026-12-29)](../../research/capabilities/video-generation/ltx-after-rebuild.md)
