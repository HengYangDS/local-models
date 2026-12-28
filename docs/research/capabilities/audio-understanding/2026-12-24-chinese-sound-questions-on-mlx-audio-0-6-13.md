---
subject: local-models:research:audio-understanding:2026-12-24-chinese-sound-questions-on-mlx-audio-0-6-13
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/audio-understanding.md
---

# Chinese sound questions on mlx-audio 0.6.13 (2026-12-24)

The Chinese sound questions to Qwen2-Audio were run again after mlx-audio was upgraded from 0.6.12 to
0.6.13. **On the 320 recorded clips every answer is the same as on 2026-12-17.** On speech mixed with a
background the model named fewer backgrounds, 6 of 72 against 10. That speech is synthesized anew in
each run, so a changed answer cannot be put down to the release.

## Recorded clips

The 320 clips of ESC-50 are the same files in both runs, asked with a Chinese question and Chinese
options. All 320 answers are the same: 51.9% are right, and five could not be read as one of the
options.

## Chinese speech over a background

Three sentences are synthesized, and each is mixed at 10 dB with the same 24 recorded backgrounds: 72
mixes, and 75 files with each sentence alone. The sentences and the backgrounds are the same in both
runs.

| Background  | Clips | Named on 2026-12-17 | Named on 2026-12-24 |
| ----------- | ----- | ------------------- | ------------------- |
| Rain        | 24    | 0                   | 0                   |
| Footsteps   | 18    | 0                   | 0                   |
| Siren       | 18    | 8                   | 5                   |
| Dog         | 12    | 2                   | 1                   |
| All of them | 72    | 10 (13.9%)          | 6 (8.3%)            |

- Matched by sentence and background, five mixes lost the right name and one gained it. The three
  sirens fewer are all behind one of the sentences. In both runs one rain mix was called a siren, not
  the same one.
- All three files with speech alone were answered "没有其他声音" ("there are no other sounds") in both runs.
- The voice is sampled at random and no seed is set, so the speech differs from run to run. None of
  the 75 files has the hash of its namesake from 2026-12-17.
- So the smaller score may come from the new speech or from the release, and this run does not tell
  which. The conclusion of the [first page](2026-12-09-qwen2-audio.md) stands on both runs: the model
  takes "someone is speaking" to mean "there is no other sound", and the background it names most
  often is the siren, 5 of 18 this time and 8 of 18 before.

## How it was run

`local-models eval audio-understanding sound-zh`, alone in its host ticket, admitted at 02:04:31 and
released at 02:07:31 on 2026-12-24 (UTC+8). mlx-audio 0.6.13, mlx 0.32.5, transformers 5.27.0. The
model is Qwen2-Audio-7B-Instruct-4bit. Peak memory was 13.09 GB, with the voice and a recognizer
loaded beside it.

## Evidence

- `build/evidence/audio/audio_zh_sound-180731.out` against `audio_zh_sound-175230.out`; the ticket is
  in `build/evidence/audio/tickets-20261223/`. File names carry the time in UTC, and the older run is
  dated in UTC.
- `build/evidence/ocr-audio-20261223/compare_zh_sound.out`: the comparison of the answers, written by
  `compare_zh_sound.py` beside it, and the check of the mixes against
  `build/evidence/audio/tickets-20261223/zh-mixes-before.sha256`. It reports 47 of 75 mixes with the
  same answer: of the other 28, 20 differ only in a final full stop and 8 in the class that was named.

## Unproved

- Whether the release changes how the model hears a background behind speech, or the speech itself.
  That needs one set of mixes read by both releases. The mixes of 2026-12-17 were overwritten by this
  run, and only their hashes were kept.
- The Chinese emotion set and the control for the order of the options were not run on 0.6.13.
