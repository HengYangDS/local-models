## 1. Prepare the release

- [ ] 1.1 Add `[protected_refs] tags = ["v*"]` to `.ethos/release.toml` and move the
      `[Unreleased]` notes to `## [0.1.0] - 2026-12-23` in `CHANGELOG.md`, leaving
      `[Unreleased]` empty.
- [ ] 1.2 Add the MIT `LICENSE`, declare `license = "MIT"` and `license-files = ["LICENSE"]` in
      `pyproject.toml`, and link the grant from `README.md`; done when the paradigm report has no
      license gap.

## 2. Checks

- [ ] 2.1 Run `mise run check` on the change; done when it exits 0.
