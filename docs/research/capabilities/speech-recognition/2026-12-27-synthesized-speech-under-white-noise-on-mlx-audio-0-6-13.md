---
subject: local-models:research:speech-recognition:2026-12-27-synthesized-speech-under-white-noise-on-mlx-audio-0-6-13
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-recognition.md
---

# Synthesized speech under white noise on mlx-audio 0.6.13 (2026-12-27)

The date is local time (UTC+8); times below are local unless a line says UTC. Of the 2026-12-09
checks, the [2026-12-23 pages](2026-12-23-chinese-asr-on-mlx-audio-0-6-13.md) and the
[2026-12-27 automatic-language page](2026-12-27-auto-language-on-mlx-audio-0-6-13.md) left the
five synthesized sentences under white noise as the one not repeated on mlx-audio 0.6.13. This
run repeats it with a declared evaluation, `speech-recognition synth-noise`, that synthesizes
the same five sentences, mixes white noise at 20, 10 and 5 dB and transcribes the clips with
the 0.6B recognizer.

## How it was run

- **Command.** `local-models eval speech-recognition synth-noise`, in a host ticket; mlx-audio
  0.6.13. The voice is `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16` at revision `a6eb4f68`
  (the TTS round trip's model) and the recognizer `narration-recognizer` (Qwen3-ASR-0.6B-bf16,
  revision `eae2b51f`), the only recognizer the 2026-12-09 table used. The script synthesizes
  the five sentences of the [TTS round trip](../speech-synthesis/2026-12-09-tts-round-trip.md),
  writes each clean clip and, for each of 20, 10 and 5 dB, mixes white noise at that target by
  RMS (noise generated first with seed `20261209`, its RMS measured, scaled to the speech's RMS
  divided by the target ratio) and writes the mix. The measured ratio of every mix rounded to
  20.0, 10.0 and 5.0 dB.
- **Ticket.** `build/runtime/work/asr-synth-noise-0613.log`: queued 16:26:02, admitted 17:14:04,
  released 17:14:20 exit 0. The run started at 17:14:05 and its last row was scored at 17:14:19.
- **Evidence.** `build/evidence/asr-zh/results/asr_synth_noise-20261227-091405.out` and its
  `.rows.jsonl`; the synthesized and mixed clips are in
  `build/evidence/noisy/run-20261227-091405/`. The 2026-12-09 mixes are in
  `build/evidence/noisy/`.

## Result

Character error rate over the 114 reference characters of the five sentences (punctuation
removed), one run:

| Condition   | CER   | Distance / ref chars | Differing sentences                                          |
| ----------- | ----- | -------------------- | ------------------------------------------------------------ |
| Clean       | 2.63% | 3 / 114              | sentence 2: "IP68" → "IP六十八"                              |
| About 20 dB | 2.63% | 3 / 114              | sentence 2, same as clean                                    |
| About 10 dB | 4.39% | 5 / 114              | sentence 2, same as clean; sentence 4: "大会议室" → "大会椅" |
| About 5 dB  | 2.63% | 3 / 114              | sentence 2, same as clean                                    |

- **Against 2026-12-09.** That table was 2.63% clean, 2.63% at 20 dB, 2.63% at 10 dB and 4.39%
  at 5 dB, whose extra error was "公司名称" → "真实名称" in sentence 5. On 0.6.13 the clean,
  20 dB and 5 dB rates are the same, and the extra error is at 10 dB instead of 5 dB, on
  sentence 4 ("会议室" → "会椅"). The TTS makes different audio for the same text each run, so
  the errors at a given level are not the same clip; the clean rate and its cause ("IP68"
  written with the number in Chinese numerals) are unchanged.
- **Speed and memory.** The TTS loaded in 2.6 s and made 25.04 s of audio in 8.18 s (2.37, 1.35,
  1.24, 1.24 and 1.98 s for the five sentences; real-time factor 0.29 to 0.44). The recognizer
  loaded in 0.3 s and transcribed each clip in 0.10 to 0.15 s. Peak resident memory of the
  process was 6.38 GB.
- **Conclusion.** On mlx-audio 0.6.13 the 2026-12-09 reading holds within the size of five
  sentences: the clean error is 2.63% from the same writing-style difference, and white noise
  at 20 dB or above changes nothing; one sentence at 10 dB and none at 5 dB gained an error in
  this run. With five sentences, one differing character moves the rate by 0.88 points, so a
  per-level rate is not comparable between runs on its own.

## Limits and unproved

- Five sentences in one synthesized voice, one run, one recognizer (0.6B, as in 2026-12-09);
  the 1.7B recognizer was not measured here.
- The noise is white noise mixed by RMS only, with no room reverberation; the human-speech
  noise sets are in the [2026-12-23 noise page](2026-12-23-chinese-asr-under-noise-on-mlx-audio-0-6-13.md).
- The TTS audio differs from run to run; the page compares rates and the differing characters,
  not the same clips.
