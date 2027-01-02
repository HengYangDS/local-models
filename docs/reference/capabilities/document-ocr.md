---
subject: local-models:reference:capability:document-ocr
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/document-ocr/glm-ocr-original-reference.md
    - ../../research/capabilities/document-ocr/ocr.md
    - ../../research/capabilities/document-ocr/glm-ocr-on-mlx-vlm-0-8-6.md
    - ../../research/capabilities/document-ocr/glm-ocr-alone-on-a-multi-column-page.md
---

# Document OCR

Read the text, and where needed the layout, of a page image. Status in the catalog: `chosen`; chosen `glm-ocr`; alternatives `qwen4-35b-a3b`. The catalog entry is `[document-ocr]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`glm-ocr` transcribes pages: 100% on the clean page and on seven of eight photographed
degradations, four characters lost at blur σ=2.5, 1.1 to 2.1 s a page. When headings and table
structure are needed, `qwen4-35b-a3b` reads the page into Markdown (3.6 to 8.4 s a page). For
layout with coordinates, the GLM-OCR SDK pipeline adds a layout model on the CPU and returns
each region with its box and class.

## Measured on this host

The two models were run back to back in one ticket on the same pages
(`build/evidence/ocr-glm-044832.out`, `ocr-degraded-044817.out`), and their degradation runs were
re-measured on 2026-12-17 (`build/evidence/ocr-glm-191627.out`, `ocr-degraded-182316.out`).
GLM-OCR alone gave the same text for all nine versions of the page again on 2026-12-23
(`build/evidence/ocr-glm-113912.out`). The pipeline ran a simple page end to end in 12 and 13
seconds (2026-12-15, `build/evidence/ocr-e2e/`, and 2026-12-23,
`build/evidence/glmocr-20261223/`) and a dense book page in 26 seconds, including server start.
Its output for both pages is the same on mlx-vlm 0.8.6 as on 0.8.4. GLM-OCR alone read the
multi-column book page the pipeline had read on 2026-12-23 (2027-01-02, 17.3 s, plain text,
page header and footer and the labels inside the diagrams included; the pipeline returns the
diagrams as images). The original GLM-OCR
checkpoint, through Transformers and MPS on 2026-10-12, returned one literal PNG with zero
character errors against 28 reference characters
(`build/evidence/local-ai-evals/20261012T1025-glm-original-reference-resume/`).

## Run it

`local-models eval document-ocr glm` and `degraded` (ticket, mlx-vlm), `pipeline` (ticket;
starts an mlx-vlm server and runs `glmocr parse` against it), `reorder` (reading order of
parsed regions, no model).

## Limits and unproved

One prompt ("Text Recognition:") was tried; handwriting, stamps and folds are untested.
GLM-OCR alone read one multi-column book page (2027-01-02); the page has no reference text, so
neither reading is scored, and the two differ in reading order in the band below its diagrams;
the pipeline's coordinates have no labelled boxes to compare with. GLM-OCR alone was last run
on mlx-vlm 0.8.6 on 2027-01-02 and the pipeline on 0.8.6 on 2026-12-23; the run of GLM-OCR
alone on 2026-12-17 used 0.8.5, and the earlier runs of both 0.8.4. `qwen4-35b-a3b` runs in Ollama and
does not depend on mlx-vlm.

## Research

- [GLM-OCR original checkpoint: one reference recognition (2026-10-12)](../../research/capabilities/document-ocr/glm-ocr-original-reference.md)
- [Document parsing (OCR) with Qwen4, clean and degraded captures (2026-12-09)](../../research/capabilities/document-ocr/ocr.md)
- [GLM-OCR and its pipeline on mlx-vlm 0.8.6 (2026-12-23)](../../research/capabilities/document-ocr/glm-ocr-on-mlx-vlm-0-8-6.md)
- [GLM-OCR alone on a multi-column book page (2027-01-02)](../../research/capabilities/document-ocr/glm-ocr-alone-on-a-multi-column-page.md)
