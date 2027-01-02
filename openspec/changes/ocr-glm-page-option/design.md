## Context

`ocr_glm.py` reads the nine degraded variants of the loose page and scores each reply against
`ocr-truth.txt`. The multi-column book page the pipeline read on 2026-12-23 has no truth file, so
the question is only what GLM-OCR alone returns for it, in which order, and how long it takes.

## Goals / Non-Goals

**Goals:** an option to read one named page with the same prompt; a missing file refused before
the model loads; the reply kept with its time.

**Non-Goals:** scoring a page without reference text; changing the prompt, the variants or the
scoring of the nine-variant run.

## Decisions

- **`--page PATH` replaces the variant list with that one image.** The prompt is the same
  `"Text Recognition:"`; the token cap is 2048 against 900 for a variant, because the book page
  holds about ten times the text of the degraded page and 900 could cut the reply. The reply text
  goes in the row and the `.out` file; no score fields are written.
- **The positional variant name stays.** `--page` and a variant name together is refused, so the
  existing invocation is unchanged.

## Risks / Trade-offs

One page, one prompt: the result describes this page only.
