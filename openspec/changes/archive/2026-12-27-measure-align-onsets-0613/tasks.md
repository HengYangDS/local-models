## 1. Measure

- [x] 1.1 Record each sentence's last unit end in `align_eval.py` and save its reports to
      `align_synthetic-<HHMMSS>.out`; done when the script's test passes.
- [x] 1.2 Make `align_onsets.py` read the newest `align_synthetic-*.out` and its speech, with a
      test; done when the test passes.
- [x] 1.3 Run `local-models eval speech-alignment synthetic` on mlx-audio 0.6.13 in a host
      ticket, then `onsets`; done when both outputs exist under `build/evidence/align/`.

## 2. Record

- [x] 2.1 Write
      `docs/research/speech-alignment/2026-12-27-onset-errors-on-mlx-audio-0-6-13.md`, link it
      from the two research indexes and the reference pages, update the unproved notes, the
      `[mlx-audio]` runtime comment and the CHANGELOG; done when each figure names its evidence
      and its time.
- [x] 2.2 Have the page and scripts read against their evidence by a reader who has not seen
      them; done when each finding is answered.

## 3. Checks

- [x] 3.1 Run `mise run check` on the change; done when it exits 0.
