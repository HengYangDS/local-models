## Context

The branch role policy sets `main` as the release branch with an independent mirror, and
`.ethos/release.toml` declares only the GitHub publication peer. The `VERSION` file is 0.1.0;
`CHANGELOG.md` follows Keep a Changelog and holds every note under `[Unreleased]`. ETHOS validates
a release against the committed version file, a declared `v*` tag in `protected_refs.tags`, and a
changelog entry whose heading names that version. A repository that declares release tags keeps a
license grant (beta.18 `ethos/repository/paradigm/license.py`): a non-empty `LICENSE`, an SPDX
`license` in `[project]` of `pyproject.toml`, and a link from `README.md`.

## Goals / Non-Goals

**Goals:** a release-policy-clean declaration, a 0.1.0 changelog entry and a complete MIT license
grant, so the accepted head can be released under the signed `v0.1.0` tag and `main` can follow
it.

**Non-Goals:** changing the version number or any code; tagging before the Change is proven and
landed.

## Decisions

- **One release entry, 0.1.0, dated 2026-12-23.** The notes already under `[Unreleased]` move
  verbatim under the first release heading; `[Unreleased]` stays as the empty top section.
- **The `v*` tag pattern is declared, not individual tags.** `protected_refs.tags = ["v*"]` is
  the form ETHOS's release policy checks, and the exact tag `v0.1.0` comes from `VERSION` at
  release time.
- **MIT, chosen by the owner on 2026-12-23.** `LICENSE` carries the MIT text with the copyright
  `2026 Yang HENG`, `pyproject.toml` declares `license = "MIT"` and `license-files = ["LICENSE"]`,
  and `README.md` links the grant under its licence section.

## Risks / Trade-offs

- The signed tagged release and the push of `main` and `v0.1.0` happen after this Change lands;
  a failure there leaves `dev` and `main` apart until the release is rerun.
