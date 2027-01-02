## 1. Add the option

- [x] 1.1 Add `--page PATH` to `ocr_glm.py`, with the refusals and the page result; done when the default nine-variant run is unchanged in code and a page run writes its text with no score.
- [x] 1.2 Add tests for the option, its refusals and a page run reading no truth file; done when they pass.

## 2. Record and check

- [x] 2.1 Add the `CHANGELOG.md` entry; done when it sits under `[Unreleased]`.
- [x] 2.2 Have the change read by a reader who has not seen it; done when each finding is answered.
- [x] 2.3 Run `mise run check`; done when it exits 0.
