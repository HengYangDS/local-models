---
subject: local-models:reference:capability:music-generation
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/music-generation/ace-step-pipeline-decision.md
    - ../../research/capabilities/music-generation/ace-step.md
    - ../../research/capabilities/music-generation/music-transcription-on-mlx-audio-0-6-13.md
    - ../../research/capabilities/music-generation/ace-step-after-rebuild.md
---

# Music generation

Compose a song with sung lyrics from a description. Status in the catalog: `chosen`; chosen `ace-step-1-5`; alternatives none. The catalog entry is `[music-generation]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`ace-step-1-5` writes a 2.6 to 4 minute song with sung lyrics in 20 to 35 seconds
(real-time factor about 0.14) in the 2026-12-09 batch; the 2026-12-29 re-run on the rebuilt
environment made them in 20.0 to 62.3 seconds (real-time factor 0.154 to 0.187). Lyric error,
median, 6.1% in Chinese and 4.3% in English in the 2026-12-09 songs, and 9.4% and 7.3% in the
2026-12-29 songs; this adds the song's singing errors to the recogniser's hearing errors, so
the lyric accuracy is at least this good.
No consumer uses it: the films are designed without music.

## Measured on this host

20 of the official examples, 10 Chinese and 10 English, every length as requested. Peak
memory 16.8 to 19.0 GB a song in MLX. The output is not
reproducible with the same seed. Re-scored on 2026-12-17 from the saved transcripts with the corrected `music_eval.py` rules; transcribed again on mlx-audio 0.6.13 on 2026-12-24 (`build/evidence/remeasure-20261223/music/transcripts-212401.json`) with the same 20 transcripts and the same rating. The re-check moved the worst songs from 30.3% and 10.7% to 30.5% and 10.5%. The 2026-12-29 re-run songs were transcribed on mlx-audio 0.6.13 and rated: lyric error median 9.4% in Chinese and 7.3% in English (`build/evidence/music/out/rated-083457.json`). Evidence: `build/evidence/music/`. The absorbed record's
`ACE-Step/acestep-v15-xl-turbo` candidate is a different checkpoint from `ace-step-1-5`; on
2026-10-12 it was not downloaded (`build/evidence/local-ai-evals/`).

## Run it

`local-models eval music-generation generate` (ticket, ace-step), `transcribe` (ticket,
mlx-audio), `rate` (pinyin comparison, no model). The script sets
`ACESTEP_MLX_VAE_CHUNK=512` itself; ACE-Step's memory-sized default of 2,048 frames held
34 GB for one song.

## Limits and unproved

The ace-step environment was rebuilt at its current path on 2026-12-17; `generate` was re-run on
2026-12-29 (10 Chinese and 10 English songs, all produced, 20.0–62.3 s a song, peak memory
16.8–19.0 GB; [research](../../research/capabilities/music-generation/ace-step-after-rebuild.md)).

## Research

- [ACE-Step XL Turbo source identity and the MiniMax Music 3 alternative (2026-10-12)](../../research/capabilities/music-generation/ace-step-pipeline-decision.md)
- [Music generation: ACE-Step 1.5 (2026-12-09)](../../research/capabilities/music-generation/ace-step.md)
- [Music transcription on mlx-audio 0.6.13 (2026-12-24)](../../research/capabilities/music-generation/music-transcription-on-mlx-audio-0-6-13.md)
- [Music generation on the rebuilt ace-step environment (2026-12-29)](../../research/capabilities/music-generation/ace-step-after-rebuild.md)
