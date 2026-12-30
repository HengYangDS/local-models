## Context

The 2026-12-29 and 2026-12-30 video re-runs produced 7 clips from the `ocean` prompt only
(8 s with LTX-2.3 and LTX-2.5, 16 s with LTX-2.5, image to video with each model, and
two-stage with and without `--low-ram`). They were generated but never judged.

## Goals / Non-Goals

**Goals:** record the judge answers and a visual check for those seven clips.

**Non-Goals:** listening (the `ocean` prompt has no speech); a control clip (each report holds
one clip); comparing picture quality between pipelines.

## Decisions

- **Run the judge on each clip's own generation report.** Each report holds one `ocean` row,
  so the existing `judge` step gives 3 answers per clip and no control clip.
- **Look at the same four-frame tiles by eye.** The judge was wrong on `ocean` before; the
  eye check is recorded beside it.

## Risks / Trade-offs

None material: a record of a measurement.
