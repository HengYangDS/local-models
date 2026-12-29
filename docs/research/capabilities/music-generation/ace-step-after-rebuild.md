---
subject: local-models:research:music-generation:ace-step-after-rebuild
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/music-generation.md
---

# Music generation on the rebuilt ace-step environment (2026-12-29)

The `generate` step of the music-generation evaluation was re-run on the ace-step environment
rebuilt at its current path on 2026-12-17. It generated the same 20 official examples (the first
10 Chinese and 10 English) with the same weights and settings as the [2026-12-09
batch](ace-step.md): weights revision `19671f4`, code commit `ca1e85f`, 8 diffusion steps, seed 42
and `ACESTEP_MLX_VAE_CHUNK=512`. All 20 songs were produced; the audio duration matched the
requested duration for every song.

| Measure                           | 10 Chinese           | 10 English           |
| --------------------------------- | -------------------- | -------------------- |
| Sum of per-song time (load aside) | 363.2 s              | 314.0 s              |
| Real-time factor                  | 0.187                | 0.154                |
| Time per song, range (median)     | 20.0–62.3 s (30.1 s) | 20.0–60.1 s (28.1 s) |
| Actual duration against requested | all 10 match         | all 10 match         |
| MLX peak per song                 | 16.81–18.58 GB       | 17.10–18.96 GB       |

Loading took 18.6 s. The PyTorch MPS driver allocation after a song peaked at 25.67 GB and the
process resident peak was 14.84 GB. Swap in use after a song was at most 18,036 MiB and the
memory pressure level was 1 after every song.

## Lyric error

The 20 songs were transcribed with Qwen3-ASR-1.7B on mlx-audio 0.6.13 and rated with the
2026-12-17 rules:

| Measure                                                | 10 Chinese | 10 English |
| ------------------------------------------------------ | ---------- | ---------- |
| Lyric error, median                                    | 9.4%       | 7.3%       |
| Mean                                                   | 11.1%      | 8.1%       |
| Worst                                                  | 26.6%      | 20.7%      |
| Control: same transcript against another song's lyrics | 115.9%     | 106.2%     |

As on the [2026-12-09 page](ace-step.md), the lyric error adds the song's singing error to the
recogniser's hearing error and cannot separate them; the control means show that the low error
comes from singing the lyrics.

## How it was run

`local-models eval music-generation generate` with no options, in host ticket 75874:
queued and admitted at 16:34:19 and released at 16:46:17 (UTC+8), 11 min 58 s in the slot,
exit 0. The precheck was `local-models doctor`, which reported the host matches the catalog.
`local-models eval music-generation transcribe build/evidence/music/out/gen-083457.json` ran in
host ticket 45986: queued 19:57:09, admitted 19:57:24, released 19:58:47 (UTC+8), exit 0;
`local-models eval music-generation rate` ran without a model.

## Evidence

- Report: `build/evidence/music/out/gen-083457.json`; the 20 songs are under
  `build/evidence/music/out/example_*/`.
- Ticket log and output: `build/evidence/music/rerun-20261229.log` and `rerun-20261229.log.out`;
  transcription ticket: `build/evidence/music/transcribe-083457.log` and `.log.out`.
- Transcripts and rating: `build/evidence/music/out/transcripts-083457.json` and
  `rated-083457.json`.
- The 2026-12-09 batch it repeats: `build/evidence/music/out/gen-212401.json`, with the same
  weights revision and code commit. The two batches ran in different tickets, so the evidence
  rules do not compare their wall-clock times.

## Unproved

The wall time per song is one observation from one ticket; across batches the evidence rules do
not compare it. The lyric error still combines singing and recognition error, from one ASR pass
over the saved songs.
