---
subject: local-models:research:entity-resolution:2026-12-27-data-department-candidates
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/README.md
---

# Data-department candidates for entity resolution (2026-12-27)

This page records the candidates of the `entity-resolution` capability that the
[2026-12-27 data-department survey](../../scenarios/data-department/2026-12-27-data-department-model-survey.md)
names. Library licences, stars and last push come from the GitHub API read on 2026-12-27; the
model's figures come from the Hugging Face API read on the same day. No library or model was
installed or run on this host.

## Libraries

| Project                        | Licence      | Note                                                                             |
| ------------------------------ | ------------ | -------------------------------------------------------------------------------- |
| moj-analytical-services/splink | MIT          | probabilistic data linkage, several SQL backends; 2,649 stars; pushed 2026-12-24 |
| dedupeio/dedupe                | MIT          | fuzzy matching and record deduplication; 4,537 stars; pushed 2025-07-29          |
| J535D165/recordlinkage         | BSD-3-Clause | record linkage and duplicate detection in Python; 1,065 stars; pushed 2024-02-21 |

## Model

| Model                                       | Params | Licence    | Tier | Note                                          |
| ------------------------------------------- | ------ | ---------- | ---- | --------------------------------------------- |
| themelder/arctic-embed-xs-entity-resolution | 0.02B  | Apache-2.0 | ≤32  | base snowflake-arctic-embed-xs; 112 downloads |

## Notes

- All three libraries are comparison and scoring frameworks, not checkpoints: they decide a
  match from features the department supplies, including embeddings.
- Embeddings from the `text-embedding` capability can serve as comparison features; its
  candidates are on the
  [2026-12-26 quant-finance candidates page](../text-embedding/2026-12-26-quant-finance-candidates.md).
- Exact keys and rule-based normalisation come first; a learned match is a feature or a score
  calibrated on labelled pairs.
- `J535D165/recordlinkage` was last pushed in 2024; check that it suits the current Python
  version before adopting it.
- No candidate was measured on this host.
