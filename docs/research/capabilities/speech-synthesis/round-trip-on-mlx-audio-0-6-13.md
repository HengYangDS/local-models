---
subject: local-models:research:speech-synthesis:round-trip-on-mlx-audio-0-6-13
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-synthesis.md
---

# Speech synthesis round trip on mlx-audio 0.6.13 (2026-12-23)

The five Chinese sentences of the [2026-12-09 round trip](tts-round-trip.md) were
synthesized and transcribed back twice on mlx-audio 0.6.13. **The character error rate is the same,
2.63%, in both runs and in the first one**, and so is its only cause: "IP68" comes back with the
number in Chinese numerals. The other four sentences come back exactly.

| Run              | Seconds to make one second of audio | Seconds for a sentence | Audio made | Model load |
| ---------------- | ----------------------------------- | ---------------------- | ---------- | ---------- |
| 2026-12-09       | 0.49 to 0.52                        | 2.0 to 3.1             | 25.8 s     | 4.3 s      |
| 2026-12-23 18:57 | 0.44 to 0.58                        | 1.9 to 2.9             | 24.6 s     | 2.9 s      |
| 2026-12-23 19:08 | 0.26 to 0.32                        | 1.2 to 2.0             | 28.2 s     | 2.1 s      |

- The run at 18:57 shared the GPU with a recognition run of the same session. The run at 19:08 did
  not, but another session's ticket was very likely held at the time; whether that one used the GPU is
  not known.
- The run at 19:08 was nearly twice as fast as the one of 2026-12-09. That is not shown to be a gain
  of the release: the runs are two weeks apart, the first was on a release before 0.6.12, and the load
  on the host then was not recorded.
- The model makes other audio for the same text each time. All fifteen files of the three runs differ,
  and the total length ranges from 24.6 to 28.2 s.

## How it was run

`local-models eval speech-synthesis round-trip`, each run in its own host ticket: 18:57:31 to
18:58:03 and 19:08:52 to 19:09:04 (UTC+8). mlx-audio 0.6.13, mlx 0.32.5, transformers 5.27.0. The
voice is Qwen3-TTS-12Hz-1.7B-Base-bf16 at revision `a6eb4f68` and the recognizer Qwen3-ASR-0.6B-bf16
at `eae2b51f`.

## Evidence

- `build/evidence/tts/run-20261223-105731/` and `run-20261223-110852/` hold the samples and rows of
  the two runs, and `tickets-20261223/` their output.
- `build/evidence/tts/before-20261223/` holds the samples of the first run. Its times were not kept in
  a file; they rest on the page of that date.

## Unproved

Five sentences in one voice. Nobody listened to the samples for this page, and neither the quality
of a cloned voice nor the peak memory was measured; both were run later, on 2027-01-02
([cloned-voice round trip](cloned-voice-round-trip.md), [round-trip peak memory](round-trip-peak-memory.md)).
