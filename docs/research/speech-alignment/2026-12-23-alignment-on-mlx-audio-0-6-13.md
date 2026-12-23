---
subject: local-models:research:speech-alignment:2026-12-23-alignment-on-mlx-audio-0-6-13
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/speech-alignment.md
---

# Forced alignment on mlx-audio 0.6.13 (2026-12-23)

All five alignment evaluations were run again on mlx-audio 0.6.13. **On real recordings the aligner
gives the same times as on 2026-12-10, to the last value.** The three evaluations on real recordings
had not been run since then. On synthesized speech the errors are of the same size as on 2026-12-17.

## Real recordings

The recordings are the files of the first runs: 346.1 s of Chinese (AISHELL-1) and 304.7 s of English
(LibriSpeech).

| Evaluation        | Values that are the same | Values that differ                                         |
| ----------------- | ------------------------ | ---------------------------------------------------------- |
| `real`            | 522                      | Times taken, peak memory and file paths                    |
| `real-positional` | 1,278                    | Times taken, a new list of the units, and 90th percentiles |
| `chunked`         | 663                      | Times taken and peak memory                                |

The 90th percentiles differ because the script changed, not the aligner. Commit `06c8b69` of
2026-12-18 corrected which value the script takes. Every sentence has the same error in both runs,
and the old rule applied to the new rows gives the old percentiles. No page here published one.

So the finding that matters most holds: a recording longer than 240 to 280 seconds, aligned whole,
collapses, and pieces of a few tens of seconds do not.

## Synthesized speech

Each run makes its own speech, so the rows below come from different audio. Errors are those of the
first word of each sentence, five sentences in each language.

| Language | Run        | Against the acoustic onset, mean / max | Against the clip start, mean / max | Units      |
| -------- | ---------- | -------------------------------------- | ---------------------------------- | ---------- |
| Chinese  | 2026-12-17 | 54 / 100 ms                            | 200 / 440 ms                       | 111 of 111 |
| Chinese  | 2026-12-23 | 72 / 110 ms                            | 248 / 520 ms                       | 111 of 111 |
| English  | 2026-12-17 | 50 / 80 ms                             | 104 / 440 ms                       | 75 of 75   |
| English  | 2026-12-23 | 24 / 40 ms                             | 200 / 440 ms                       | 75 of 75   |

Chinese is a little worse and English a little better. The aligner places times on 80 ms frames, so
the largest error is about one frame and a half.

## White noise

Errors are against the clip start. "Jumps" counts the sentences whose error moved by more than 300 ms
from the clean recording of the same run.

| Signal to noise | Chinese, mean / max | Chinese jumps | English, mean / max | English jumps |
| --------------- | ------------------- | ------------- | ------------------- | ------------- |
| Clean           | 280 / 440 ms        |               | 152 / 360 ms        |               |
| 20 dB           | 296 / 440 ms        | 0             | 152 / 360 ms        | 0             |
| 10 dB           | 344 / 600 ms        | 1             | 264 / 600 ms        | 1             |
| 5 dB            | 376 / 600 ms        | 1             | 696 / 1,200 ms      | 3             |
| 0 dB            | 424 / 760 ms        | 2             | 616 / 1,200 ms      | 2             |

At 20 dB the times are about the clean ones. From 10 dB down one to three sentences in each language
jump, by up to 1.2 s from their place. The unit counts stay full in all ten conditions. Counted the
same way, the run of 2026-12-17 had 0, 1, 1 and 2 jumps in Chinese and 0, 1, 1 and 4 in English: the
same start at 10 dB, with other sentences and other audio.

## How it was run

`local-models eval speech-alignment` with `real`, `real-positional`, `chunked`, `synthetic` and
`noisy`, each alone in its host ticket, between 19:13 and 19:29 (UTC+8). mlx-audio 0.6.13, mlx 0.32.5,
transformers 5.27.0.

## Evidence

- `build/evidence/align/real/`: `align_real-111413.out`, `align_real2-112333.out` and
  `align_chunked-112514.out`, against `align_real-090616.out`, `align_real2-102517.out` and
  `align_chunked-101025.out`. `build/evidence/speech-20261223/compare.out` holds the comparison, and
  `compare.py` beside it wrote it.
- `build/evidence/align/run-20261223-synthetic/` holds the speech of that run and `onset_errors.py`,
  which applies the rule of `align_onsets.py` to both runs. For 2026-12-17 it gives the published
  figures.
- `build/evidence/align/align_noisy-112823.out` and `run-20261223-noisy/`. The output of every ticket
  is in `build/evidence/align/tickets-20261223/`.
- `build/evidence/align/before-20261223/` holds the speech of 2026-12-17.

## Unproved

What makes a long recording collapse is still not known. Real noise, room echo and accents were not
tested, and the end of the last word was not measured again.
