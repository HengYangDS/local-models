## 1. Shared core

- [x] 1.1 Add `derived(source, pattern, replacement)` to `src/local_models/core/paths.py`,
      exiting when the name does not change; done when the paths test shows a derived sibling
      name and the refusal on an unchanged one.
- [x] 1.2 Add `src/local_models/core/host.py` with `SWAP_STOP_MIB`, `swap_used_mib()` and
      `pressure_level()`, parsed as Python 3.11; done when `tests/core/test_host.py` covers a
      reading and an unreadable one.
- [x] 1.3 Add `Model.snapshot()` to `src/local_models/core/catalog.py`; done when the catalog
      test shows the pinned path under `HF_HUB_CACHE` and the refusal when no revision is
      declared.

## 2. Measurement scripts

- [x] 2.1 In `video_eval.py` and `music_eval.py`, import the host readings and `derived`, drop
      the copies, and close every file with a `with` block; done when the suite passes and both
      scripts parse as Python 3.11.
- [x] 2.2 In `audio_zh_sound.py`, rewrite `pick_zh` to scope a denial to its clause; in
      `audio_emotion_zh.py`, drop the unused `forward` parameter of `zh_prompt`; in both and in
      `audio_emotion_control.py` remove the duplicate imports; done when the sound test covers
      "没有雨声", "不是狗叫，是警笛" and "没有其他声音".
- [x] 2.3 In `ocr_glm.py` and `document_ocr/pipeline.py`, take the snapshot from
      `catalog.Model.snapshot()`, and make the pipeline wait against a monotonic clock; done
      when the pipeline test advances a fake clock to the deadline and shows the pinned path.
- [x] 2.4 In `ocr_degraded.py`, correct the `photo` variant description and close the truth
      read; in `reorder_regions.py`, print the per-region audit only under `--dry-run` and move
      its self-test into `tests/capabilities/document_ocr/test_reorder_regions.py`; done when
      that test file passes.
- [x] 2.5 In `mmembed_eval.py`, record the picture token counts observed and close the ESC-50
      CSV read; done when the script parses as Python 3.11 and the lint passes.
- [x] 2.6 Remove the duplicate top-level imports and repeated path inserts from the measurement
      scripts that carried them; done when scanning the scripts finds no duplicate.

## 3. Product modules

- [x] 3.1 In `live_replay.py`, give each run its own seconds ledger; done when a same-day second
      run reads and writes only its own rows.
- [x] 3.2 In `render_cards.py`, substitute the four placeholders in one pass; done when a card
      text containing `__LEVELS__` and `__NOTE__` appears verbatim in the page.
- [x] 3.3 In `symphron_samples.py`, remove `selftest` and `--selftest` and default `--out` to
      `paths.evidence("symphron-samples")`; done when the ledgers test passes without calling
      `--selftest`.
- [x] 3.4 In `eval_set.py`, `score.py`, `judge_items.py`, `project_items.py`, `proposals.py`
      and `judge.py`, drop the dead parameter and hand-parsed arguments, guard empty input, and
      let `judge.main` take `argv`; done when the scoring and judge tests cover empty input,
      one row, unknown flags and the `main` paths.

## 4. Documents and tests

- [x] 4.1 Update `tests/capabilities/test_declarations.py` to allow `local_models.core.host`
      and `local_models.core.catalog` and to compile them in the oldest runtime; done when the
      declarations tests pass.
- [x] 4.2 Update `AGENTS.md`'s script rule, append the dated amendment to
      `docs/decisions/dr-0001-capability-layout.md`, add the spec delta and record the Change in
      `CHANGELOG.md`; done when OpenSpec validation and Prettier pass.

## 5. Checks and review

- [x] 5.1 Run `mise run check`; done when every check passes (the ticket of 2026-12-17 15:14
      CST exited 0 with uv lock, Ruff format and lint, the suite with coverage, OpenSpec
      validation and Prettier all passing).
- [x] 5.2 Review the Change independently and read-only, and answer each finding in code or in
      `design.md`; done when no finding is open (two Must fix and one Nice to have findings
      answered, see `design.md`).
