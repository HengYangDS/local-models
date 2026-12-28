---
subject: local-models:research:document-ocr:2026-12-23-glm-ocr-on-mlx-vlm-0-8-6
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/document-ocr.md
---

# GLM-OCR and its pipeline on mlx-vlm 0.8.6 (2026-12-23)

mlx-vlm, which runs GLM-OCR here, was upgraded from 0.8.5 to 0.8.6 on 2026-12-23. GLM-OCR alone and
the pipeline that adds a layout model were run again. **Both give the same text as before, and the
pipeline the same regions and boxes.**

## GLM-OCR alone

One page in nine versions: clean, seven with one fault of a photograph each, and one that combines blur,
shadow, shrinking and JPEG compression. The text of every version is
the same as on 2026-12-17, on 0.8.5.

| Version                                                                                                                  | Characters missed of 137, both runs |
| ------------------------------------------------------------------------------------------------------------------------ | ----------------------------------- |
| Clean; tilted by 3 and 7 degrees; perspective; shadow; shrunk to 700 pixels and enlarged again; all combined; blur σ=1.2 | 0                                   |
| Blur σ=2.5                                                                                                               | 4                                   |

A page took 1.2 to 2.1 s, with much other work on the host.

## The pipeline with layout

Page 3 of a book (`book-p2.png`, two columns above and four below) was read with the options of a run
of 2026-12-13: layout threshold 0.25 and one server sequence, with four workers. The number of workers
in that run is not recorded.

- All 28 regions have the same box, outline, label and text. The raw output (`_model.json`: boxes, text
  and order) is the same byte for byte.
- After the step that puts the regions in reading order (`reorder`, no model), the Markdown is the
  same byte for byte too. The output kept from 2026-12-13 had already been reordered. The pipeline's own
  output has not, so seven of its regions stand in a different order until `reorder` is run.

The sample page of 2026-12-15, whose run gave the published 12 seconds for a page, was read with the
same options as then. Its three output files, the Markdown, the regions and the raw output, are
the same byte for byte: six regions, of which four are text, one a table and one a formula.

Both earlier runs of the pipeline were on mlx-vlm 0.8.4; none on 0.8.5 is recorded. The layout model
runs in the environment of glmocr, whose libraries were replaced on 2026-12-19. So the comparison spans
two changed environments, and the output is the same across both.

## How it was run

- `local-models eval document-ocr glm`, admitted at 19:39:06 and released at 19:39:25 (UTC+8).
- `local-models eval document-ocr pipeline`, once for each page, with a layout threshold of 0.25, one
  server sequence and four workers: 20:34:36 to 20:35:02 for the book page and 20:47:46 to 20:47:59 for
  the sample page, the start of the server included.
- Each run was alone in its host ticket. GLM-OCR ran on mlx-vlm 0.8.6, mlx 0.32.5 and
  transformers 5.27.0; the layout model on glmocr 0.1.5, transformers 5.27.1 and torch 2.16.0. The
  model is `zai-org/GLM-OCR` at the revision the catalog pins, `2e85a628`.

## Evidence

- `build/evidence/ocr-glm-113912.out` against `ocr-glm-191627.out`; the ticket is in
  `build/evidence/ocr-glm/tickets-20261223/`.
- `build/evidence/glmocr-20261223/` holds both pages' output, the reordered book page and the tickets;
  `build/evidence/glmocr-p2-025-seq1/` is the run of 2026-12-13 and `ocr-e2e/` that of 2026-12-15.
- `build/evidence/ocr-audio-20261223/`: `compare.py` wrote `compare.out`, and `match_regions.py` the
  region lines of `compare_pipeline.out`. Its lines on equal bytes come from `cmp`.

## Unproved

- Two pages and nine versions of one page do not show that every page reads the same.
- The run made the nine images again from the same page with the same code. Those of 2026-12-17 were
  overwritten, so that the images are equal is not shown.
- The other thresholds, the option that keeps headers and footers, and more than one server sequence
  were not run again.
