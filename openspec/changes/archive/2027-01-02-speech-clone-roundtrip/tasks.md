## 1. Add the option and fixture

- [x] 1.1 Add the FLEURS reference fixture (`clone-reference.json` and `.wav`) and check its digest; done when the fixture test passes.
- [x] 1.2 Add `--clone` to `audio_eval.py` and declare `clone-round-trip`; done when the default run is unchanged apart from the language name and the clone run passes the reference clip.
- [x] 1.3 Add tests for the default and clone calls; done when they pass.

## 2. Check

- [x] 2.1 Have the change read by a reader who has not seen it; done when each finding is answered.
- [x] 2.2 Run `mise run check`; done when it exits 0.
