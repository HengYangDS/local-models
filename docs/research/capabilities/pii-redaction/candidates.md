---
subject: local-models:research:pii-redaction:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# PII redaction candidates

Candidates for the `pii-redaction` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs at the read dates the surveys name; the
shared method is the [survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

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
