---
subject: local-models:reference:capability:speech-alignment
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/speech-alignment/2026-12-09-forced-alignment.md
---

# Speech alignment

Place each word of a known transcript on the recording's timeline. Status in the catalog: `chosen`; chosen `qwen3-forced-aligner-0-6b`; alternatives none. The catalog entry is `[speech-alignment]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`qwen3-forced-aligner-0-6b` places each word of a known transcript on the recording. Use
word starts, not ends, and align in pieces of a few tens of seconds: aligned whole, a
recording longer than 240 to 280 seconds collapses, with every later sentence pinned to one
time. filmkit's longest recording is 166.8 seconds, below that.

## Measured on this host

- Synthetic speech (re-measured 2026-12-17): start error against the acoustic onset at
  most 100 ms (mean 54 ms in Chinese, 50 ms in English), about one 80 ms frame; against
  the clip start it reaches 440 ms, which is the synthesizer's lead-in silence. Ends
  overrun by up to 530 ms (2026-12-09, not re-measured). About 130 to 170 times real time.
- Real speech (AISHELL-1, LibriSpeech) aligned in ten-sentence pieces: median 70 ms in
  Chinese with none over a second, median 55 ms in English with four sentences early by
  1.6 to 1.7 s at speaker changes.
- White noise (re-measured 2026-12-17): at 20 dB errors are about the clean ones; at
  10 dB one sentence in each language jumps (0.6 s in Chinese, 1.28 s in English), and
  from 10 dB down one to three sentences jump, by up to 1.28 s. Unit counts stay full at
  111 and 75 in every condition.
- Evidence: `build/evidence/align/` (`align_synthetic-163813.out` and
  `align_noisy-182424.out` from 2026-12-17).

## Run it

`local-models eval speech-alignment synthetic`, `real`, `real-positional`, `chunked`,
`noisy` (ticket, mlx-audio); `onsets` measures acoustic starts without a model.

## Limits and unproved

The cause of the collapse is not established (position-encoding overflow is ruled out).
filmkit's own check does not test that times increase, so a collapsed result would pass it;
this was read from its code, not run against a long recording. A consumer that relies on the
times needs that check. The 2026-12-09 measurements used mlx-audio releases before
0.6.12. The synthetic and noisy evaluations were re-measured on 2026-12-17 with the
pinned 0.6.12; the real-speech evaluation was not re-run (its script fixes do not change
a published value).

## Research

- [2026-12-09-forced-alignment](../../research/speech-alignment/2026-12-09-forced-alignment.md)
