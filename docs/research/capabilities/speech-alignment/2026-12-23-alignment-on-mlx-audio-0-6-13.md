---
subject: local-models:research:speech-alignment:2026-12-23-alignment-on-mlx-audio-0-6-13
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-alignment.md
---

# Forced alignment on mlx-audio 0.6.13 (2026-12-23)

The five alignment evaluations that load the aligner were run again on mlx-audio 0.6.13. **On real
recordings the start of every sentence is where the [first measurement](2026-12-09-forced-alignment.md)
put it**: 100 sentences, aligned whole and in pieces. Those runs are from 2026-12-10, on a release
before 0.6.12, and had not been repeated. On synthesized speech the errors are of the same size as on
2026-12-17, on 0.6.12.

## Real recordings

The recordings are the files of the first runs: 346.1 s of Chinese (AISHELL-1) and 304.7 s of English
(LibriSpeech).

| Evaluation        | Values in the output that are the same | Values that differ                                         |
| ----------------- | -------------------------------------- | ---------------------------------------------------------- |
| `real`            | 522                                    | Times taken, peak memory and file paths                    |
| `real-positional` | 1,278                                  | Times taken, a new list of the units, and 90th percentiles |
| `chunked`         | 663                                    | Times taken and peak memory                                |

The start of the first word of each sentence is the only time from the aligner that the first runs
kept, and it is the same in every case. The other values in the counts are inputs and figures derived
from these. The times of the other words, and the ends, were not kept then and could not be compared.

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

Chinese is a little worse and English a little better. The aligner places times on 80 ms frames. The
largest error is 1.4 frames, a little more than the rounding to a frame that the first page gives as
the cause.

Chinese was aligned at 22 times real time in the first call of the process and English at 160 times in
the second. On 2026-12-17 the two calls ran at 129 and 162 times.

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
same start at 10 dB, and in Chinese the same first sentence, on other audio. The first page counts
three English jumps at 0 dB; the fourth moved by 320 ms, just over the limit used here.

## How it was run

`local-models eval speech-alignment` with `real`, `real-positional`, `chunked`, `synthetic` and
`noisy`, each alone in its host ticket, between 19:13 and 19:29 (UTC+8). mlx-audio 0.6.13, mlx 0.32.5,
transformers 5.27.0. The aligner is Qwen3-ForcedAligner-0.6B-bf16 and the voice
Qwen3-TTS-12Hz-1.7B-Base-bf16, read from the film tools' pinned copies `narration-aligner` and
`narration-voice`, as in the earlier runs. Their files were not compared with the catalog's revisions.

## Evidence

- `build/evidence/align/real/`: `align_real-111413.out`, `align_real2-112333.out` and
  `align_chunked-112514.out`, against `align_real-090616.out`, `align_real2-102517.out` and
  `align_chunked-101025.out`. `build/evidence/speech-20261223/compare.out` holds the comparison, and
  `compare.py` beside it wrote it.
- `build/evidence/align/run-20261223-synthetic/` holds the speech of that run and `onset_errors.py`,
  which applies the rule of `align_onsets.py` to both runs. For 2026-12-17 it gives the published
  figures.
- `build/evidence/align/align_noisy-112823.out` and `run-20261223-noisy/`; for 2026-12-17,
  `align_synthetic-163813.out` and `align_noisy-182424.out`. The output of every ticket
  is in `build/evidence/align/tickets-20261223/`.
- `build/evidence/align/before-20261223/` holds the speech of 2026-12-17.

## Unproved

What makes a long recording collapse is still not known. Real noise, room echo and accents were not
tested, and the end of the last word was not measured again.
