## 1. Prepare the release

- [ ] 1.1 Set `VERSION` to 0.2.0 and move the `[Unreleased]` notes under `## [0.2.0] - 2026-12-29` in `CHANGELOG.md`, leaving `[Unreleased]` empty.
- [ ] 1.2 Run `mise run check`, `openspec validate --all --strict` and the Prettier check; done when all three pass.
