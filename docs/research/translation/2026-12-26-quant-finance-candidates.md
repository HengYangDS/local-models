---
subject: local-models:research:translation:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/README.md
---

# Quant-finance candidates for translation (2026-12-26)

This page records the candidates of the `translation` capability that the
[2026-12-26 quant-finance survey](../quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Parameter counts and licences come from the Hugging Face API read on 2026-12-25 and
2026-12-26. No model was downloaded or measured on this host; the tier is an estimate from the
parameter count (BF16 about 2.2 GB per 1B parameters with 10 % overhead).

## Candidates

| Model                            | Params | Licence             | Tier | Note            |
| -------------------------------- | ------ | ------------------- | ---- | --------------- |
| tencent/Hy-MT3-7B                | 7.5B   | Apache-2.0          | ≤32  | multilingual    |
| IndexTeam/Index-Translate-9B     | 9.65B  | Apache-2.0          | ≤32  | multilingual    |
| IndexTeam/Index-Translate-2B     | 2.27B  | Apache-2.0          | ≤32  | smaller sibling |
| google/translategemma-4b-it      | 4.3B   | Gemma Terms (gated) | ≤32  | multilingual    |
| facebook/nllb-200-distilled-600M | ~0.6B  | CC-BY-NC-4.0        | ≤32  | non-commercial  |

## Notes

- All five fit the at most 32 GB tier.
- `facebook/nllb-200-distilled-600M` is non-commercial; `google/translategemma-4b-it` is
  gated under the Gemma Terms.
- The catalog's reason for omitting translation is that the general text model translates
  better in context without another model; these candidates were listed for a dedicated model.
- No candidate was measured on this host.
