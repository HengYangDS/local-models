---
subject: local-models:research:entity-relation-extraction:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/README.md
---

# Quant-finance candidates for entity and relation extraction (2026-12-26)

This page records the candidates of the `entity-relation-extraction` capability that the
[2026-12-26 quant-finance survey](../quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Parameter counts and licences come from the Hugging Face API read on 2026-12-25 and
2026-12-26. No model was downloaded or measured on this host; the tier is an estimate from the
parameter count (BF16 about 2.2 GB per 1B parameters with 10 % overhead).

## Candidates

| Model                     | Params | Licence         | Tier | Note                                             |
| ------------------------- | ------ | --------------- | ---- | ------------------------------------------------ |
| urchade/gliner_multi-v2.1 | 0.29B  | Apache-2.0      | ≤32  | zero-shot NER; companies, people, metrics        |
| Babelscape/mrebel-large   | 0.61B  | CC-BY-NC-SA-4.0 | ≤32  | multilingual relation extraction; non-commercial |

## Notes

- Both are small models, 0.29B and 0.61B parameters, and fit the at most 32 GB tier.
- `Babelscape/mrebel-large` is non-commercial; `urchade/gliner_multi-v2.1` is Apache-2.0.
- The effect named by the capability is pulling named entities and the relations between them
  out of text. A general text model can also be prompted to do this; nothing here compares the
  two.
- No candidate was measured on this host, and none on Chinese finance text. Validate any use
  on the department's own labelled samples first.
