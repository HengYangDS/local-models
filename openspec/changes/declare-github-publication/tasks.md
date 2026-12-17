## 1. Declaration

- [x] 1.1 Add `.ethos/release.toml` with the GitHub peer (`role = "private_distribution"`,
      `git_remote = "origin"`, capabilities `repository` and `publication`); done when
      `ethos publish --ref refs/heads/dev --probe-remote --expect-head <sha>` on the Change commit
      no longer reports `publication_peers_missing` (the accepted-`dev` probe follows landing).
- [x] 1.2 Point DR-0001's evidence section at `openspec/changes/archive/2026-12-17-capability-layout/`
      and record the declaration in `CHANGELOG.md`; done when `mise run check` passes.

## 2. Review

- [x] 2.1 Review the Change independently, read-only, and answer each finding in the declaration or
      in `design.md`; done when no finding is open.
