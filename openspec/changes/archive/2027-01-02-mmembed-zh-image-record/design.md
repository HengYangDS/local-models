## Context

Ticket 4127 translated the Flickr8k English captions of the first 100 images into Simplified
Chinese with Ollama's `qwen4:35b-a3b-q4_K_M` (100 batch replies, no single fallback, 139.9 s).
Ticket 21221 ran the cross-modal evaluation with `--zh-captions`: 15:14:33 admitted, 15:15:35
released, exit 0. The fixture is `fixtures/flickr8k-captions-zh.json`.

## Goals / Non-Goals

**Goals:** put the run, the numbers and the fixture's provenance in the record; say what the
numbers do not show.

**Non-Goals:** scoring the English subset as a new headline; translating all 500 images; bf16.

## Decisions

- **The numbers are one run.** The English subset (100 images, 500 captions) and the Chinese
  captions of the same images are reported together so the two are like for like; the 500-image
  English row is the same run and equals the 2026-12-09 one.
- **The Chinese reference is a machine translation.** The record says so and treats the Chinese
  figures as including translation quality.

## Risks / Trade-offs

13 of 100 Chinese images are not first, and the report keeps no per-image rows, so which they
are is not recorded.
