---
subject: local-models:research:visual-understanding:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/visual-understanding.md
---

# Quant-finance candidates for visual understanding (2026-12-26)

This page records the vision-language candidates of the `visual-understanding` capability that
the
[2026-12-26 quant-finance survey](../../scenarios/quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Parameter counts and licences come from the Hugging Face API read on 2026-12-25 and
2026-12-26; No model was measured for this page; weight estimates follow the [survey method](../../../governance/surveys.md).

## Candidates

| Model                     | Params           | Licence      | Tier position and weight estimate           | Quant use                                     |
| ------------------------- | ---------------- | ------------ | ------------------------------------------- | --------------------------------------------- |
| Qwen3-VL-32B-Instruct     | 33.4B dense      | Apache-2.0   | ≤32 at Q4 18.4 GiB; 32 to 64 at Q8 32.4 GiB | report charts, candlestick charts, PDF layout |
| Qwen3-VL-30B-A3B-Instruct | 31.1B, 3B active | Apache-2.0   | ≤32 at Q4 about 18 GB                       | charts and documents                          |
| Qwen2.5-VL-72B-Instruct   | 72B dense        | Qwen licence | 32 to 64 at Q4 about 44 to 50 GB            | high-accuracy charts and documents            |

## Notes

- `Qwen4-35B-A3B`, the catalog's chosen model for this capability, and `gemma-4-31B-it` also
  accept images; `Nemotron-3.5-Super-VL-120B-A12B` is a vision-language model too. Their rows
  are on the
  [text-generation candidates page](../text-generation/2026-12-26-quant-finance-candidates.md).
- This capability reads charts, tables and layouts when reasoning over a document;
  extraction of a document to structured text belongs to `document-ocr`.
- `Qwen2.5-VL-72B-Instruct` is under the Qwen licence.
