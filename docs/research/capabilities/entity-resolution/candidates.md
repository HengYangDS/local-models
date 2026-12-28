---
subject: local-models:research:entity-resolution:candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Entity resolution candidates

Candidates for the `entity-resolution` capability that the scenario surveys name. Parameter counts and
licences come from the Hugging Face and GitHub APIs at the read dates the surveys name; the
shared method is the [survey method](../../../governance/surveys.md). No model was downloaded
or measured on this host unless a note says so.

## Record-linkage libraries

| Project                        | Licence      | Note                                                                             |
| ------------------------------ | ------------ | -------------------------------------------------------------------------------- |
| moj-analytical-services/splink | MIT          | probabilistic data linkage, several SQL backends; 2,649 stars; pushed 2026-12-24 |
| dedupeio/dedupe                | MIT          | fuzzy matching and record deduplication; 4,537 stars; pushed 2025-07-29          |
| J535D165/recordlinkage         | BSD-3-Clause | record linkage and duplicate detection in Python; 1,065 stars; pushed 2024-02-21 |

## Record-linkage model

| Model                                       | Params | Licence    | Tier | Note                                          |
| ------------------------------------------- | ------ | ---------- | ---- | --------------------------------------------- |
| themelder/arctic-embed-xs-entity-resolution | 0.02B  | Apache-2.0 | ≤32  | base snowflake-arctic-embed-xs; 112 downloads |

## Schema matching

| Model                                 | Params | Licence    | Tier position                                    | Note                |
| ------------------------------------- | ------ | ---------- | ------------------------------------------------ | ------------------- |
| LihSheng/qwen3.5-0.8b-schema-matching | 0.87B  | Apache-2.0 | ≤32                                              | 0.8B schema matcher |
| LihSheng/qwen3-14b-schema-matching    | 14.77B | Apache-2.0 | ≤32 at Q8 about 16 GB; 32–64 at BF16 about 33 GB | 14B schema matcher  |

## Notes

- All three libraries are comparison and scoring frameworks, not checkpoints: they decide a
  match from features the department supplies, including embeddings.
- Embeddings from the `text-embedding` capability can serve as comparison features; its
  candidates are on the
  [text-embedding candidates page](../text-embedding/candidates.md).
- Exact keys and rule-based normalisation come first; a learned match is a feature or a score
  calibrated on labelled pairs.
- `J535D165/recordlinkage` was last pushed in 2024; check that it suits the current Python
  version before adopting it.
- No candidate was measured on this host.
- Both are fine-tunes for matching columns or fields across schemas; the effect is record
  linkage at the schema level, so it belongs to `entity-resolution`, not to
  `entity-relation-extraction`.
- The card reports nine downloads for each on the API read; they are unproved candidates, not
  qualified models.
- The record-linkage libraries on the
  [record-linkage libraries](#record-linkage-libraries) remain the
  general-purpose option; a schema matcher is a comparison feature or a candidate generator
  beside them.
- No candidate was measured on this host.
