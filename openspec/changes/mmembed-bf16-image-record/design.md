## Context

Ticket 45071 ran the cross-modal evaluation with `--model google/embeddinggemma-2 --zh-captions`
on 2027-01-02 (queued 15:51:53, admitted 15:52:18, released 15:54:17, exit 0). The bf16 snapshot
is revision `f9972ac`, the cache's main revision and the one the 2026-12-09 bf16 audio run used.

## Goals / Non-Goals

**Goals:** put the bf16 numbers for the image and text tasks in the record beside the 4-bit ones
and say what one run each shows.

**Non-Goals:** repeats or variance estimates; the other cached snapshot `914f7f89`; video.

## Decisions

- **One run each, stated as such.** The difference between 4-bit and bf16 is given as the two
  runs' numbers; no claim of noise or significance is made.
- **Audio rows are the same as the 2026-12-09 bf16 run**, which is a second run of that task.

## Risks / Trade-offs

The 100-image rows move in steps of one point, so small differences are one image.
