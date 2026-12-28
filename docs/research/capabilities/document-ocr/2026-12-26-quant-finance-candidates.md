---
subject: local-models:research:document-ocr:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/document-ocr.md
---

# Quant-finance candidates for document OCR (2026-12-26)

This page records the candidates of the `document-ocr` capability that the
[2026-12-26 quant-finance survey](../../scenarios/quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Parameter counts and licences come from the Hugging Face API read on 2026-12-25 and
2026-12-26. No model was measured for this page; host figures are on the capability reference page, and the [survey method](../../../governance/surveys.md) holds the tier arithmetic.

## Candidates

| Model                             | Params | Licence                                                     | Tier | Note                                                                                                |
| --------------------------------- | ------ | ----------------------------------------------------------- | ---- | --------------------------------------------------------------------------------------------------- |
| zai-org/GLM-OCR                   | 1.3B   | MIT                                                         | ≤32  | chosen; measured (document-ocr reference)                                                           |
| deepseek-ai/DeepSeek-OCR-2        | 3.4B   | Apache-2.0                                                  | ≤32  | structured document OCR                                                                             |
| PaddlePaddle/PaddleOCR-VL-1.8     | 0.96B  | Apache-2.0                                                  | ≤32  | OCR and layout; the 1.0B PaddleOCR-VL is the earlier model                                          |
| ibm-granite/granite-docling-v2-2b | 2.7B   | Apache-2.0                                                  | ≤32  | document to structured output                                                                       |
| rednote-hilab/dots.ocr            | 3.0B   | MIT                                                         | ≤32  | document OCR                                                                                        |
| PaddlePaddle/PP-DocLayoutV3       | n/r    | Apache-2.0                                                  | ≤32  | layout analysis                                                                                     |
| opendatalab/MinerU2.5-Pro         | n/r    | code Apache-2.0 plus additional terms; weights not verified | n/r  | PDF to Markdown and tables; a commercial licence is needed above 100M MAU or US$20M monthly revenue |

## Notes

- Research reports are the weak spot of OCR: tables and dense layouts need a spot check on the
  department's own samples.
- This capability owns extraction of a document to structured text; the vision-language models
  of `visual-understanding` read charts, tables and layouts when reasoning over the document is
  needed.
- `opendatalab/MinerU2.5-Pro` weights are not verified: the repository is gated, and the
  commercial licence threshold is above 100M MAU or US$20M monthly revenue.
