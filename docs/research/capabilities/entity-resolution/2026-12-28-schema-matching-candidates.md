---
subject: local-models:research:entity-resolution:2026-12-28-schema-matching-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Schema-matching candidates (2026-12-28)

This page records the schema-matching candidates that the
[2026-12-28 data-department survey](../../scenarios/data-department/2026-12-28-platform-and-operations-model-survey.md)
names under `entity-resolution`: deciding whether a column, field or record in one schema refers
to the same entity as one in another. Parameter counts and licences come from the Hugging Face
API read on 2026-12-28. No model was downloaded or measured on this host; the tier follows the
[survey method](../../../governance/surveys.md).

## Candidates

| Model                                 | Params | Licence    | Tier position                                    | Note                |
| ------------------------------------- | ------ | ---------- | ------------------------------------------------ | ------------------- |
| LihSheng/qwen3.5-0.8b-schema-matching | 0.87B  | Apache-2.0 | ≤32                                              | 0.8B schema matcher |
| LihSheng/qwen3-14b-schema-matching    | 14.77B | Apache-2.0 | ≤32 at Q8 about 16 GB; 32–64 at BF16 about 33 GB | 14B schema matcher  |

## Notes

- Both are fine-tunes for matching columns or fields across schemas; the effect is record
  linkage at the schema level, so it belongs to `entity-resolution`, not to
  `entity-relation-extraction`.
- The card reports nine downloads for each on the API read; they are unproved candidates, not
  qualified models.
- The record-linkage libraries on the
  [data-department candidates page](2026-12-27-data-department-candidates.md) remain the
  general-purpose option; a schema matcher is a comparison feature or a candidate generator
  beside them.
- No candidate was measured on this host.
