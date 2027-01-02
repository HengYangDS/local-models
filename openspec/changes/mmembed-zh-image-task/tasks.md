## 1. Add the option and the fixture

- [x] 1.1 Add `--zh-captions` to `mmembed_eval.py` and the `image_zh` and `image_en_same_images` rows; done when the default report has neither key and the option adds both.
- [x] 1.2 Add the fixture `fixtures/flickr8k-captions-zh.json` from the translation run.
- [x] 1.3 Add tests for the option and for the default report; done when they pass.

## 2. Record and check

- [x] 2.1 Add the `CHANGELOG.md` entry; done when it sits under `[Unreleased]`.
- [ ] 2.2 Have the change read by a reader who has not seen it; done when each finding is answered.
- [x] 2.3 Run `mise run check`; done when it exits 0.
