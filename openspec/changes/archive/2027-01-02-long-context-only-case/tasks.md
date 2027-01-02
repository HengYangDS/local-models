## 1. Add the option

- [x] 1.1 Add `--only NAME` to `llama_longctx.py` and `only` to the report; done when the default run is unchanged and `--only multi-10` runs that case.
- [x] 1.2 Add tests for `--only` and for an unknown name being refused before the model loads; done when both pass.

## 2. Record and check

- [x] 2.1 Add the `CHANGELOG.md` entry; done when it sits under `[Unreleased]`.
- [x] 2.2 Have the change read by a reader who has not seen it; done when each finding is answered.
- [x] 2.3 Run `mise run check`; done when it exits 0.
