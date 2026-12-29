## Context

`VERSION` holds 0.2.0 and `CHANGELOG.md` follows Keep a Changelog with all notes under
`[Unreleased]`. Since `v0.2.0` the accepted branch gained the `docs/` layout test gate, the
music-generation and video-generation re-runs on the rebuilt environments, the lyric error of
the re-run songs and the history rewriting guide. ETHOS derives the release tag `v<version>`
from the committed `VERSION` file and requires a changelog heading that names that version.

## Goals / Non-Goals

**Goals:** a release-policy-clean version bump and changelog entry, so the accepted head can be
released under the signed `v0.3.0` tag and `main` can advance to it.

**Non-Goals:** changing any code or catalog fact; tagging or publishing before the Change is
proven and landed.

## Decisions

- **0.3.0, not 0.2.1.** The unreleased notes include a new guide and a new test gate; under
  Semantic Versioning a 0.x minor release carries both.
- **The notes move verbatim.** The `[Unreleased]` block becomes `## [0.3.0] - 2026-12-29`;
  `[Unreleased]` stays as the empty top section.

## Risks / Trade-offs

- The signed tag, the move of `main` and the publication happen after this Change lands; a
  failure there leaves `dev` and `main` apart until the release is rerun.
