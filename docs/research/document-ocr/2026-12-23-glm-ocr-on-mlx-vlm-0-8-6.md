---
subject: local-models:research:document-ocr:2026-12-23-glm-ocr-on-mlx-vlm-0-8-6
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/document-ocr.md
---

# GLM-OCR and its pipeline on mlx-vlm 0.8.6 (2026-12-23)

mlx-vlm, which runs GLM-OCR here, was upgraded from 0.8.5 to 0.8.6 on 2026-12-23. GLM-OCR alone and
the pipeline that adds a layout model were run again. **Both give the same text as before, and the
pipeline the same regions and boxes.**

## GLM-OCR alone

One page in nine versions: clean, and eight that imitate a photograph. The text of every version is
the same as on 2026-12-17, on 0.8.5.

| Version                                                                              | Characters missed of 137, both runs |
| ------------------------------------------------------------------------------------ | ----------------------------------- |
| Clean; tilted by 3 and 7 degrees; perspective; shadow; small; photograph; blur σ=1.2 | 0                                   |
| Blur σ=2.5                                                                           | 4                                   |

A page took 1.2 to 2.1 s, against 1.1 to 1.3 s on 2026-12-17, with much other work on the host. That
does not show a slower release.

## The pipeline with layout

The second page of a book was read with the options of a run of 2026-12-13, on 0.8.4: layout
threshold 0.25, one server sequence, four workers.

- All 28 regions have the same box, outline, label and text. The output file of the layout model is
  the same byte for byte.
- After the step that puts the regions in reading order (`reorder`, no model), the Markdown is the
  same byte for byte too. The stored output of 2026-12-13 had been through that step and the pipeline
  does not run it, so before it seven regions stand in another order.

The sample page of 2026-12-15, whose run gave the published 12 seconds for a page, was read with the
same options as then. Its three output files, the Markdown, the regions and the output of the layout
model, are the same byte for byte: six regions, of which four are text, one a table and one a formula.

## How it was run

- `local-models eval document-ocr glm`, admitted at 19:39:06 and released at 19:39:25 (UTC+8).
- `local-models eval document-ocr pipeline`, once for each page, with a layout threshold of 0.25, one
  server sequence and four workers: 20:34:36 to 20:35:02 for the book page and 20:47:46 to 20:47:59 for
  the sample page, the start of the server included.
- Each run was alone in its host ticket. mlx-vlm 0.8.6, mlx 0.32.5, transformers 5.27.0 and glmocr
  0.1.5. The model is `zai-org/GLM-OCR` at the revision the catalog pins, `2e85a628`.

## Evidence

- `build/evidence/ocr-glm-113912.out` against `ocr-glm-191627.out`.
- `build/evidence/glmocr-20261223/` holds both pages' output, the reordered book page and the tickets;
  `build/evidence/glmocr-p2-025-seq1/` is the run of 2026-12-13 and `ocr-e2e/` that of 2026-12-15.
- `build/evidence/ocr-audio-20261223/` holds the comparison scripts and their output.

## Unproved

- Two pages and nine versions of one page do not show that every page reads the same.
- The other thresholds, the option that keeps headers and footers, and more than one server sequence
  were not run again.
