## Context

`align_onsets.py` measured the forced aligner's sentence boundaries against the waveform's
acoustic onset and offset on 2026-12-09: start error at most 100 ms in Chinese and 80 ms in
English, end of the last word overrunning by up to 530 ms. It reads `align_rescore.out` (the
2026-12-09 rescore, whose script is gone) and `zh.wav`/`en.wav`, with the clip starts hard-coded.
On 2026-12-23 the synthetic evaluation was repeated on mlx-audio 0.6.13; a helper in
`build/evidence/align/run-20261223-synthetic/` applied the onset rule to its first-unit starts
(mean 72 and 24 ms, max 110 and 40 ms), but that run kept no last-unit end, so the end error
could not be compared.

## Goals / Non-Goals

**Goals:** one runnable `onsets` evaluation that reads the latest `synthetic` run; start and end
errors against the waveform measured on mlx-audio 0.6.13; the reference pages and runtime
comment no longer list `onsets` as not run again.

**Non-Goals:** changing the aligner, the voice or the sentences; measuring the real-speech or
noisy runs again.

## Decisions

- **`align_eval.py` records the end.** `per_sentence` gains `last_unit` and `aligner_end_s`; the
  report is written to `align_synthetic-<HHMMSS>.out` as `align_real`, `align_real2`,
  `align_chunked` and `align_noisy` already do, so `onsets` has a file to read.
- **`onsets` reads the newest synthetic report.** Like `asr_noise_analysis.result_file`, it
  takes the newest `align_synthetic-*.out` by modification time, or a path given as its
  argument, and the `zh.wav`/`en.wav` that the same run wrote into `build/evidence/align/`.
  Clip starts come from the report's `truth_s`, not from hard-coded numbers.
- **The boundary scan is plain Python over frame levels.** The frame count is about 3,000, so
  the rule is a small function over a list of levels and is tested without numpy.
- **Run `synthetic` again, not only `onsets`.** The 2026-12-23 output lacks ends; a fresh
  `synthetic` run on 0.6.13 gives both starts and ends from one run. The 2026-12-23 speech stays
  in `build/evidence/align/run-20261223-synthetic/`.

## Risks / Trade-offs

- The voice synthesizes new audio each run, so the numbers are a new run's, not the 2026-12-23
  run's; the page compares them as two runs of the same check, not clip by clip.
- Re-running `synthetic` overwrites `build/evidence/align/zh.wav` and `en.wav`; the 2026-12-23
  files are already kept in `run-20261223-synthetic/`.

## Survey

`tool-survey "对齐起止点对照声学起止的复测脚本修改"` on 2026-12-27 found no installed skill,
library skill, CLI or tool covering the check; the existing alignment scripts are modified in
place.
