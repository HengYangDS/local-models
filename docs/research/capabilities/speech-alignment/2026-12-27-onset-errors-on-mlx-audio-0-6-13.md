---
subject: local-models:research:speech-alignment:2026-12-27-onset-errors-on-mlx-audio-0-6-13
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-alignment.md
---

# Aligner sentence starts and ends against the acoustic waveform on mlx-audio 0.6.13 (2026-12-27)

The date is local time (UTC+8). The [2026-12-09 page](2026-12-09-forced-alignment.md) compared the
pinned aligner's sentence boundaries with the waveform: the first word's start and the last word's
end against the acoustic onset and offset of each sentence. The
[2026-12-23 page](2026-12-23-alignment-on-mlx-audio-0-6-13.md) repeated the synthetic check on
mlx-audio 0.6.13 and applied the onset rule to the first-word starts with a helper script, but
that run kept no last-word end, so the end of a sentence had not been measured since 2026-12-09.
The declared `onsets` evaluation still read the 2026-12-09 aligner output. This run makes `onsets`
read the newest `synthetic` run and repeats `synthetic` on mlx-audio 0.6.13, so starts and ends
come from one run.

## How it was run

- **Command.** `local-models eval speech-alignment synthetic` in a host ticket on mlx-audio 0.6.13,
  then `local-models eval speech-alignment onsets` (no model). The aligner is
  Qwen3-ForcedAligner-0.6B-bf16 and the voice Qwen3-TTS-12Hz-1.7B-Base-bf16, read from the film
  tools' pinned copies `narration-aligner` and `narration-voice`; their files were not compared
  with the catalog's revisions. The voice loaded in 1.4 s and made 27.36 s of Chinese and 30.56 s
  of English speech; the aligner loaded in 0.3 s.
- **Ticket.** `build/evidence/align/tickets-20261227/synthetic.log`: queued 18:46:36, admitted
  19:02:31, released 19:02:50 exit 0. Its `.out` beside it holds the events: the voice and aligner
  load times, the run's report written at 19:02:49, and the report itself.
- **Evidence.** `build/evidence/align/align_synthetic-110249.out` (the run's reports) with
  `zh.wav` and `en.wav` of the same run; `build/evidence/align/align_onsets-113048.out` (the
  waveform bounds and the errors). The 2026-12-23 speech is in
  `build/evidence/align/run-20261223-synthetic/`.

## Result

Errors are the aligner's time minus the waveform's time: a negative start error is early, a
positive end error is an overrun. Five sentences in each language; the aligner returned 111 of
111 Chinese units and 75 of 75 English units.

| Language | Run        | Start against onset, mean / max | End against offset, mean / max | Units      |
| -------- | ---------- | ------------------------------- | ------------------------------ | ---------- |
| Chinese  | 2026-12-09 | 54 / 100 ms                     | 84 / 150 ms                    | 111 of 111 |
| Chinese  | 2026-12-27 | 64 / 90 ms                      | 84 / 150 ms                    | 111 of 111 |
| English  | 2026-12-09 | 50 / 80 ms                      | 244 / 530 ms                   | 75 of 75   |
| English  | 2026-12-27 | 42 / 90 ms                      | 220 / 500 ms                   | 75 of 75   |

- **Per sentence, 2026-12-27.** Chinese start errors −50, −50, +70, −90 and −60 ms, end errors
  +70, +60, +150, +50 and +90 ms; English start errors −90, −20, +20, −50 and −30 ms, end errors
  +120, +230, +130, +120 and +500 ms.
- **Against the clip start.** The 2026-12-27 run gives 168 / 440 ms in Chinese and 264 / 800 ms in
  English, against 248 / 520 and 200 / 440 ms on 2026-12-23. The 800 ms is English sentence 4,
  whose speech starts 0.85 s into its clip; against the acoustic onset the same sentence is 50 ms
  early. The clip start includes the synthesizer's lead-in silence.
- **Against 2026-12-09.** The starts stay within 90 ms in both languages, about one 80 ms frame,
  and every end is late: the last word's end overruns the speech by 50 to 150 ms in Chinese and
  120 to 500 ms in English, against up to 530 ms on 2026-12-09. The largest is English sentence 5,
  whose aligner end is 29.92 s against a waveform offset of 29.42 s.
- **Speed and memory.** The aligner took 1.2 s for the 27.36 s Chinese recording (23 times real
  time) and 0.16 s for the 30.56 s English one (191 times). Peak resident memory was 6.7 GB,
  6.68 GB on the Chinese pass and 6.70 GB on the English one.
- **Conclusion.** On mlx-audio 0.6.13 the 2026-12-09 reading holds: a word's start is placed
  within about one frame of the acoustic onset and is usable; the end of the last word overruns
  by up to half a second and is not usable. `onsets` now reads the newest `synthetic` run and
  measures both ends of each sentence.

## Limits and unproved

- Five sentences per language in one voice, one run; the speech is new audio each run, so the
  rows are not the same clips.
- The end of the last word was measured on clean synthesized speech only; the noisy runs and the
  real recordings were not measured again.
