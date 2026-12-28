---
subject: local-models:research:text-classification:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/text-classification.md
---

# Quant-finance candidates for text classification (2026-12-26)

This page records the finance-classifier candidates of the `text-classification` capability
that the
[2026-12-26 quant-finance survey](../../scenarios/quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Parameter counts and licences come from the Hugging Face API read on 2026-12-25 and
2026-12-26. No model was measured for this page; the [survey method](../../../governance/surveys.md) holds the tier arithmetic.

## Candidates

| Model                             | Params | Licence         | Tier | Note                                             |
| --------------------------------- | ------ | --------------- | ---- | ------------------------------------------------ |
| ProsusAI/finbert                  | 0.11B  | CC-BY-NC-SA-4.0 | ≤32  | English financial-news sentiment; non-commercial |
| yiyanghkust/finbert-tone          | n/r    | undeclared      | ≤32  | English tone; the card gives no size             |
| yiyanghkust/finbert-tone-chinese  | 0.10B  | Apache-2.0      | ≤32  | Chinese tone                                     |
| bardsai/finance-sentiment-zh-base | 0.10B  | Apache-2.0      | ≤32  | Chinese sentiment                                |
| ahmedrachid/FinancialBERT         | n/r    | undeclared      | ≤32  | English sentiment; the card gives no size        |
| nlpaueb/sec-bert-base             | ~0.11B | CC-BY-SA-4.0    | ≤32  | US SEC filing classification                     |
| nbroad/ESG-BERT                   | 0.11B  | undeclared      | ≤32  | ESG topic classification                         |

## Notes

- Finance classifiers are English-heavy; validate any Chinese use on a labelled sample first.
- `ProsusAI/finbert` is non-commercial; `yiyanghkust/finbert-tone`,
  `ahmedrachid/FinancialBERT` and `nbroad/ESG-BERT` declare no licence.
- The catalog's chosen model for this capability is `Qwen4-35B-A3B`, a general LLM listed on the
  [text-generation candidates page](../text-generation/2026-12-26-quant-finance-candidates.md).
- Entity and relation extraction is the separate capability `entity-relation-extraction`.
