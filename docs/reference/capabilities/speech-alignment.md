---
subject: local-models:reference:capability:speech-alignment
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/speech-alignment/forced-alignment.md
    - ../../research/capabilities/speech-alignment/alignment-on-mlx-audio-0-6-13.md
    - ../../research/capabilities/speech-alignment/onset-errors-on-mlx-audio-0-6-13.md
    - ../../research/capabilities/speech-alignment/filmkit-validation-on-the-collapsed-alignment.md
---

# Speech alignment

Place each word of a known transcript on the recording's timeline. Status in the catalog: `chosen`; chosen `qwen3-forced-aligner-0-6b`; alternatives none. The catalog entry is `[speech-alignment]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`qwen3-forced-aligner-0-6b` places each word of a known transcript on the recording. Use
word starts, not ends, and align in pieces of a few tens of seconds: aligned whole, a
recording longer than 240 to 280 seconds collapses, with every later sentence pinned to one
time. filmkit's longest recording is 166.8 seconds, below that.

## Measured on this host

- Synthetic speech (2026-12-17 on mlx-audio 0.6.12; 2026-12-23 and 2026-12-27 on 0.6.13,
  each on its own audio): start error against the acoustic onset at most 110 ms (mean 54, 72
  and 64 ms in Chinese, 50, 24 and 42 ms in English), 1.4 frames of 80 ms; against the clip
  start it reaches 800 ms, which is the synthesizer's lead-in silence. The last word's end
  overruns the speech by 50 to 150 ms in Chinese and 120 to 500 ms in English (2026-12-27;
  up to 530 ms on 2026-12-09). About 130 to 200 times real time, though the first call of a
  process can be much slower (22 times on 2026-12-23, 23 times on 2026-12-27).
- Real speech (AISHELL-1, LibriSpeech) aligned in ten-sentence pieces: median 70 ms in
  Chinese with none over a second, median 55 ms in English with four sentences early by 1.6
  to 1.7 s at speaker changes.
- White noise (2026-12-17 and 2026-12-23): at 20 dB errors are about the clean ones; at 10 dB
  one sentence in each language moves by more than 300 ms from its clean place, to an error
  of 0.6 to 1.28 s, and at 0 dB two to four of the five do. Unit counts stay full at 111 and
  75 in every condition.
- Evidence: `build/evidence/align/` (the files of each run are named on the research pages).

## Run it

`local-models eval speech-alignment synthetic`, `real`, `real-positional`, `chunked`,
`noisy` (ticket, mlx-audio); `onsets` reads the newest `synthetic` run and compares each
sentence's first and last word with the acoustic onset and offset, without a model.

## Limits and unproved

The cause of the collapse is not established (position-encoding overflow is ruled out).
filmkit's own check does not test that times increase. Run on the 2026-12-23 alignments
(2027-01-02, filmkit commit `8fc274a8`), it refused no pause on the Chinese collapsed whole
alignment (0 refused, 174 repeated item starts); the English alignments were refused at long
unmarked pauses that the chunked alignment shares (33 whole, 21 chunked). A consumer that
relies on the times needs its own check that they increase. The five evaluations that load the aligner were run again on mlx-audio
0.6.13 on 2026-12-23. On the real recordings the start of all 100 sentences is the same as in
the first run, which used a release before 0.6.12; the times of the other words were not kept
then and could not be compared.

## Research

- [Forced alignment with Qwen3-ForcedAligner-0.6B (2026-12-09)](../../research/capabilities/speech-alignment/forced-alignment.md)
- [Forced alignment on mlx-audio 0.6.13 (2026-12-23)](../../research/capabilities/speech-alignment/alignment-on-mlx-audio-0-6-13.md)
- [Aligner sentence starts and ends against the acoustic waveform on mlx-audio 0.6.13 (2026-12-27)](../../research/capabilities/speech-alignment/onset-errors-on-mlx-audio-0-6-13.md)
- [filmkit's validation on the collapsed long-recording alignment (2027-01-02)](../../research/capabilities/speech-alignment/filmkit-validation-on-the-collapsed-alignment.md)
