---
subject: local-models:research:safety-filtering:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/README.md
---

# Quant-finance candidates for safety filtering (2026-12-26)

This page records the candidates of the `safety-filtering` capability that the
[2026-12-26 quant-finance survey](../quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Parameter counts and licences come from the Hugging Face API read on 2026-12-25 and
2026-12-26. No model was downloaded or measured on this host; the tier is an estimate from the
parameter count (BF16 about 2.2 GB per 1B parameters with 10 % overhead).

## Candidates

| Model                               | Params | Licence                      | Tier | Note                                 |
| ----------------------------------- | ------ | ---------------------------- | ---- | ------------------------------------ |
| ibm-granite/granite-guardian-4.1-8b | 8.4B   | Apache-2.0                   | ≤32  | input and output risk classification |
| mistralai/Shieldstral-1.0-3B        | 3.8B   | Apache-2.0                   | ≤32  | safety filtering                     |
| Qwen/Qwen3Guard-Gen-8B              | 8.2B   | Apache-2.0                   | ≤32  | safety filtering                     |
| meta-llama/Llama-Guard-4-12B        | 12.0B  | other (Llama licence, gated) | ≤32  | safety filtering                     |
| google/shieldgemma-2-4b-it          | 4.3B   | Gemma Terms (gated)          | ≤32  | safety filtering                     |

## Notes

- PII redaction is the separate capability `pii-redaction`; its candidate is
  `openai/privacy-filter`.
- The adversarial-detection part of `seldonio/alibi-detect`, listed under `anomaly-detection`,
  belongs here.
- `meta-llama/Llama-Guard-4-12B` is gated under the Llama licence and
  `google/shieldgemma-2-4b-it` under the Gemma Terms.
- No candidate was measured on this host.
