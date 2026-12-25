---
subject: local-models:research:pii-redaction:2026-12-26-quant-finance-candidates
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/README.md
---

# Quant-finance candidates for PII redaction (2026-12-26)

This page records the candidate of the `pii-redaction` capability that the
[2026-12-26 quant-finance survey](../quant-finance/2026-12-26-quant-finance-model-survey.md)
names. Parameter count and licence come from the Hugging Face API read on 2026-12-25 and
2026-12-26. The model was not downloaded or measured on this host; the tier is an estimate from
the parameter count (BF16 about 2.2 GB per 1B parameters with 10 % overhead).

## Candidates

| Model                 | Params | Licence    | Tier | Note                        |
| --------------------- | ------ | ---------- | ---- | --------------------------- |
| openai/privacy-filter | 1.4B   | Apache-2.0 | ≤32  | PII detection and redaction |

## Notes

- The guardrail models the survey lists in its compliance and safety section serve
  `safety-filtering`, not this capability: they classify unsafe content, while this capability
  finds personal identifiers and removes or masks them.
- No candidate was measured on this host. A redaction model is a compliance control, so
  measure its recall on the department's own document types before relying on it.
