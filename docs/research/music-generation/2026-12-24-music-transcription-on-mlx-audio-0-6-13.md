---
subject: local-models:research:music-generation:2026-12-24-music-transcription-on-mlx-audio-0-6-13
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/music-generation.md
---

# Music transcription on mlx-audio 0.6.13 (2026-12-24)

The lyric error rate of the generated songs is measured by transcribing them with Qwen3-ASR-1.7B on
mlx-audio. The 20 songs of [2026-12-09](2026-12-09-ace-step.md), 10 Chinese and 10 English, were
transcribed again on 0.6.13. **All 20 transcripts are the same as those scored on 2026-12-17**, and
so is the rating of every song.

| Measure, after the 2026-12-17 rules | 10 Chinese | 10 English |
| ----------------------------------- | ---------- | ---------- |
| Lyric error, median                 | 6.1%       | 4.3%       |
| Mean                                | 9.5%       | 4.9%       |
| Worst                               | 30.5%      | 10.5%      |

The songs are the stored files of the run that generated them (the manifest and the score are dated
2026-12-11); the transcription read copies of the manifests that name them. Transcription took 61.8 s for the 20 songs.

## How it was run

`local-models eval music-generation transcribe` on the copied manifests, admitted at 10:29:52 and
released at 10:31:23 (UTC+8), alone in its host ticket. mlx-audio 0.6.13. The rating was then made
without a model by `local-models eval music-generation rate`.

## Evidence

- `build/evidence/remeasure-20261223/music/transcripts-212401.json` and `rated-212401.json`, beside
  `gen-212401.json`; the ticket is in `build/evidence/remeasure-20261223/tickets/`.
- Compared with `build/evidence/music/out/score-212401.json` and `rated-212401-recheck.json`.

## Unproved

The songs were read from stored files; generating again on the
present ace-step environment was not repeated.
