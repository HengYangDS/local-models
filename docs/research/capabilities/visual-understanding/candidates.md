---
subject: local-models:research:visual-understanding:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/visual-understanding.md
---

# Visual understanding candidates

Candidates for the `visual-understanding` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs read on 2026-12-25 and 2026-12-26; the shared method is the
[survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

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
  [text-generation candidates page](../text-generation/candidates.md).
- This capability reads charts, tables and layouts when reasoning over a document;
  extraction of a document to structured text belongs to `document-ocr`.
- `Qwen2.5-VL-72B-Instruct` is under the Qwen licence.
