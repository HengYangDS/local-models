---
subject: local-models:research:speech-synthesis:round-trip-peak-memory
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-synthesis.md
---

# Round-trip peak memory (2027-01-02)

The speech-synthesis reference page gave a peak memory of about 6.2 GB from the 2026-12-09
survey's summary table and said no file under `build/evidence/tts/` holds it. On 2027-01-02
`audio_eval.py` gained a `memory` row with the MLX peak (`mlx.core.get_peak_memory()`) and the
process peak RSS (`resource.getrusage`), and `round-trip` and `clone-round-trip` were run again
in back-to-back tickets.

## Results

| Run                | Ticket | CER   | MLX peak | Process peak RSS | TTS load | ASR load | RTF          | Audio   |
| ------------------ | ------ | ----- | -------- | ---------------- | -------- | -------- | ------------ | ------- |
| `round-trip`       | 26352  | 2.63% | 8.08 GB  | 3.33 GB          | 4.0 s    | 2.0 s    | 0.53 to 0.85 | 24.48 s |
| `clone-round-trip` | 27751  | 2.63% | 8.66 GB  | 6.32 GB          | 2.2 s    | 2.4 s    | 0.31 to 0.44 | 27.60 s |

- Both memory values cover TTS and ASR in one process and do not say which model holds the
  peak.
- Both runs scored 2.63% over 114 characters; the one difference in each was sentence 2,
  「IP68」, written as 「 I P 六十八」 by the default voice and 「IP 六十八」 by the cloned voice.
- The MLX peak is above the about 6.2 GB of the 2026-12-09 survey's summary table. The two
  were not measured by the same recorded method: the survey's figure has no file under `tts/`,
  and the new value covers both models.
- The two runs' process peak RSS differs (3.33 against 6.32 GB); each is one run.

## How it was run

Each run alone in a host ticket. Times are UTC+8, read from each `.ticket.log`.

| Step               | Report                                            | Ticket | Queued   | Admitted | Released |
| ------------------ | ------------------------------------------------- | ------ | -------- | -------- | -------- |
| `round-trip`       | `round-trip-memory-20270102.ticket.log.out`       | 26352  | 22:50:06 | 22:50:06 | 22:50:32 |
| `clone-round-trip` | `clone-round-trip-memory-20270102.ticket.log.out` | 27751  | 22:50:38 | 22:51:37 | 22:51:53 |

Qwen3-TTS-12Hz-1.7B-Base-bf16 and Qwen3-ASR-0.6B-bf16 through mlx-audio.

## Evidence

- `build/evidence/tts/round-trip-memory-20270102.ticket.log` and `.ticket.log.out`;
  `clone-round-trip-memory-20270102.ticket.log` and `.ticket.log.out`, holding the times, the
  reference and hypothesis of each sentence, the overall character error rate and the
  `mlx peak ... GB  peak rss ... GB` line.
- `build/evidence/tts/audio_eval-20270102-145006.rows.jsonl` (default) and
  `audio_eval-20270102-145138.rows.jsonl` (cloned), each ending with the `memory` row.

## Unproved

- One run each; no repeat or variance estimate.
- The peak covers TTS and ASR together; a per-model peak was not measured.
- Nobody listened to the samples.
