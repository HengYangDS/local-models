## 1. Gate

- [ ] 1.1 Add `tests/core/test_docs_layout.py` asserting the closed set of `docs/` top-level entries and the `subject`, `role` and `state` front-matter keys of every page; done when the test passes on the current tree and fails when a page is placed outside the role homes.
- [ ] 1.2 Record the check under `[Unreleased]` in `CHANGELOG.md`.
- [ ] 1.3 Run `mise run check`, `openspec validate --all --strict` and the Prettier check; done when all three pass.
