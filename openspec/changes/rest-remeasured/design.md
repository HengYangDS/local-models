## Context

Four evaluations remained. Each keeps answers of its own, so a new run can be compared with the old
one value by value. The transcriptions of music and the listening check write a file named after
their input, which would overwrite the record of the earlier run.

## Goals / Non-Goals

**Goals:** say for each of the four whether its earlier result holds on the runtime of today, with
the evidence named.

**Non-Goals:** changing a chosen model; measuring the generation of music or video, which run in their own
environments; the Nemotron measurements.

## Decisions

- **The inputs of music and video are copies.** Their manifests, with the paths corrected to the
  moved evidence folder, are under `build/evidence/remeasure-20261223/`, so the new files are
  written beside them and the older records stay.
- **No speed is compared.** All four runs were single observations on a busy host.

## Risks / Trade-offs

- The Chinese emotion run of 2026-12-10 was made before script repairs; the answers are the same,
  which shows the repairs did not change them.
