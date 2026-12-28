---
subject: local-models:research:translation:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Translation candidates

Candidates for the `translation` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs at the read dates the surveys name; the
shared method is the [survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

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
