---
subject: local-models:reference:capability:document-ocr
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/document-ocr/2026-10-12-glm-ocr-original-reference.md
    - ../../research/document-ocr/2026-12-09-ocr.md
    - ../../plans/2026-12-13-ocr-pipeline-closeout.md
---

# Document OCR

Read the text, and where needed the layout, of a page image. Status in the catalog: `chosen`; chosen `glm-ocr`; alternatives `qwen4-35b-a3b`. The catalog entry is `[document-ocr]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`glm-ocr` transcribes pages: 100% on the clean page and on seven of eight photographed
degradations, four characters lost at blur σ=2.5, 1.1 to 1.3 s a page. When headings and table structure are
needed, `qwen4-35b-a3b` reads the page into Markdown (3.6 to 8.4 s a page). For layout
with coordinates, the GLM-OCR SDK pipeline adds a layout model on the CPU and returns each
region with its box and class.

## Measured on this host

The two models were run back to back in one ticket on the same pages
(`build/evidence/ocr-glm-044832.out`, `ocr-degraded-044817.out`), and their degradation
runs were re-measured on 2026-12-17 (`build/evidence/ocr-glm-191627.out`,
`ocr-degraded-182316.out`). The pipeline ran one page
end to end in 12 seconds including server start (`build/evidence/ocr-e2e/`).
The original GLM-OCR checkpoint, through Transformers and MPS on 2026-10-12, returned one
literal PNG with zero character errors against 28 reference characters
(`build/evidence/local-ai-evals/20261012T1025-glm-original-reference-resume/`).

## Run it

`local-models eval document-ocr glm` and `degraded` (ticket, mlx-vlm), `pipeline` (ticket;
starts an mlx-vlm server and runs `glmocr parse` against it), `reorder` (reading order of
parsed regions, no model).

## Limits and unproved

One prompt ("Text Recognition:") was tried; handwriting, stamps, folds and multi-column
pages are untested; the pipeline's coordinates have no labelled boxes to compare with. The
2026-12-09 measurements used mlx-vlm 0.8.4; the 2026-12-17 re-run used the pinned 0.8.5.

## Research

- [2026-10-12-glm-ocr-original-reference](../../research/document-ocr/2026-10-12-glm-ocr-original-reference.md)
- [2026-12-09-ocr](../../research/document-ocr/2026-12-09-ocr.md)
- [2026-12-13-ocr-pipeline-closeout](../../plans/2026-12-13-ocr-pipeline-closeout.md)
