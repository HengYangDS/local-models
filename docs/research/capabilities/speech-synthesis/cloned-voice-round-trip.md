---
subject: local-models:research:speech-synthesis:cloned-voice-round-trip
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-synthesis.md
---

# Cloned-voice round trip with Qwen3-TTS (2027-01-02)

The [2026-12-23 page](round-trip-on-mlx-audio-0-6-13.md) noted that the quality of a cloned
voice was not measured. On 2027-01-02 `local-models eval speech-synthesis clone-round-trip`
spoke the same five Chinese sentences in a voice cloned from a 4.02-second FLEURS Chinese clip
(`fixtures/tts/clone-reference.wav`, 「然而在这方面，申根区有点像一个国家。」), and
`round-trip` ran the default voice in the next ticket. Both ran on mlx-audio and now pass the
model's language name `chinese`; earlier runs passed `zh`, which the model ignores and leaves
the language to detection.

## Results

| Run                | Ticket | CER           | TTS load | ASR load | RTF          | Audio per sentence | Total audio |
| ------------------ | ------ | ------------- | -------- | -------- | ------------ | ------------------ | ----------- |
| `clone-round-trip` | 67418  | 2.63% (3/114) | 2.5 s    | 1.0 s    | 0.73 to 1.04 | 4.16 to 5.92 s     | 26.00 s     |
| `round-trip`       | 70409  | 2.63% (3/114) | 1.5 s    | 0.9 s    | 0.57 to 0.80 | 3.44 to 5.36 s     | 23.12 s     |

- Both runs scored 2.63% over 114 characters. The one difference in each was sentence 2,
  「这款耳机支持IP68防水，单次充电可以续航八个小时。」: the cloned voice came back as
  「IP六十八」 and the default voice as 「 IP 六十八」, the number in Chinese numerals. The other
  four sentences came back exactly in both.
- The cloned audio ran longer for each sentence (4.16 to 5.92 s against 3.44 to 5.36 s) and
  took more time per second of audio (RTF 0.73 to 1.04 against 0.57 to 0.80) in these two
  tickets.
- Neither run's RTF is compared with the 0.26 to 0.58 of 2026-12-23: the tickets differ and the
  load on the host then was not recorded.
- The character error rate equals that of the 2026-12-09 and 2026-12-23 default-voice runs.

## How it was run

Each run alone in a host ticket. Times are UTC+8.

| Step               | Report                                     | Ticket | Queued   | Admitted | Released |
| ------------------ | ------------------------------------------ | ------ | -------- | -------- | -------- |
| `clone-round-trip` | `clone-round-trip-20270102.ticket.log.out` | 67418  | 19:30:30 | 19:30:29 | 19:30:57 |
| `round-trip`       | `round-trip-20270102.ticket.log.out`       | 70409  | 19:31:13 | 19:31:13 | 19:31:34 |

Qwen3-TTS-12Hz-1.7B-Base-bf16 and Qwen3-ASR-0.6B-bf16 through mlx-audio.

## Evidence

- `build/evidence/tts/clone-round-trip-20270102.ticket.log` and `.ticket.log.out`; and
  `round-trip-20270102.ticket.log` and `.ticket.log.out`, holding the TTS and ASR times, the
  reference and hypothesis of each sentence and the overall character error rate.
- `build/evidence/tts/audio_eval-20270102-113030.rows.jsonl` (cloned) and
  `audio_eval-20270102-113113.rows.jsonl` (default). The script writes its five samples as
  `eval_1.wav` to `eval_5.wav` in `build/evidence/tts/`; the later default run overwrote the
  five of the cloned run.

## Unproved

- Five sentences and one reference clip of 4.02 seconds; the published claim is a 3-second
  reference. One run each.
- Voice similarity to the reference was not scored: no speaker verification model is on this
  host. The round trip says the cloned voice speaks the words, not how close its timbre is.
- Nobody listened to the samples, and peak memory was not measured.
