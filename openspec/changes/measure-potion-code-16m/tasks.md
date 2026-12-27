## 1. Measure

- [x] 1.1 Add `--model` to `blink_eval.py` (passed to `SembleIndex.from_path`, recorded in the
      evidence JSON); done when `--help` lists it and the evidence names the model.
- [x] 1.2 Run `blink_eval.py` for `minishlab/blink-code-16M-int8` and
      `minishlab/potion-code-16M-v2` on this repository with semble 0.9.2; done when both
      evidence files exist under `build/evidence/`.

## 2. Record

- [x] 2.1 Write `docs/research/code-retrieval/2026-12-27-potion-code-16m.md`, link it from the
      two research indexes and the reference page, update the reference page's unproved note,
      and add a CHANGELOG bullet; done when each figure names its evidence and its time.
- [x] 2.2 Have the page and script change read by a reader who has not seen them; done when each
      finding is answered.

## 3. Checks

- [x] 3.1 Run `mise run check` on the change; done when it exits 0.
