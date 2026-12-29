## 1. Prepare the release

- [x] 1.1 Set `VERSION` to 0.3.0 and move the `[Unreleased]` notes under `## [0.3.0] - 2026-12-29` in `CHANGELOG.md`, leaving `[Unreleased]` empty.
- [x] 1.2 Have the Change read by a reader who has not seen it; done when each finding is answered.
- [x] 1.3 Run `mise run check`, `openspec validate --all --strict` and the Prettier check; done when all three pass.
