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

- Synthetic speech: start error at most 90 ms, about one 80 ms frame; ends overrun by up to
  530 ms. About 170 times real time once loaded.
- Real speech (AISHELL-1, LibriSpeech) aligned in ten-sentence pieces: median 70 ms in
  Chinese with none over a second, median 55 ms in English with four sentences early by
  1.6 to 1.7 s at speaker changes.
- White noise: down to 10 dB English is unchanged and Chinese errors grow by 30 to 60 ms;
  from 5 dB one sentence at a time jumps, by up to 1.28 s.
- Evidence: `build/evidence/align/`.

## Run it

`local-models eval speech-alignment synthetic`, `real`, `real-positional`, `chunked`,
`noisy` (ticket, mlx-audio); `onsets` measures acoustic starts without a model.

## Limits and unproved

The cause of the collapse is not established (position-encoding overflow is ruled out).
filmkit's own check does not test that times increase, so a collapsed result would pass it;
this was read from its code, not run against a long recording. A consumer that relies on the
times needs that check. The measurements used mlx-audio releases before 0.6.12, which this host now has.

## Research

- [2026-12-09-forced-alignment](../../research/speech-alignment/2026-12-09-forced-alignment.md)
