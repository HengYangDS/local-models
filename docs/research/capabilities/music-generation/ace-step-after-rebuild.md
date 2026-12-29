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
| Total generation time             | 363.2 s              | 314.0 s              |
| Real-time factor                  | 0.187                | 0.154                |
| Time per song, range (median)     | 20.0–62.3 s (30.1 s) | 20.0–60.1 s (28.1 s) |
| Actual duration against requested | all 10 match         | all 10 match         |
| MLX peak per song                 | 16.81–18.58 GB       | 17.10–18.96 GB       |

Loading took 18.6 s against 21.8 s on 2026-12-09. The PyTorch MPS driver allocation peak stayed
at 25.67 GB and the process resident peak at 14.84 GB, the same as the 2026-12-09 batch. Swap in
use after a song was at most 18,036 MiB and the memory pressure level was 1 after every song.

## How it was run

`local-models eval music-generation generate` with no options, alone in host ticket 75874:
queued and admitted at 16:34:19 and released at 16:46:17 (UTC+8), 11 min 58 s in the slot,
exit 0. The precheck was `local-models doctor`, which reported the host matches the catalog.

## Evidence

- Report: `build/evidence/music/out/gen-083457.json`; the 20 songs are under
  `build/evidence/music/out/example_*/`.
- Ticket log and output: `build/evidence/music/rerun-20261229.log` and `rerun-20261229.log.out`.
- The 2026-12-09 batch it repeats: `build/evidence/music/out/gen-212401.json`. Its wall time
  is named only to show the settings and weights are the same; the two batches ran in different
  tickets, so their times are not compared.

## Unproved

The lyric error rate of the new songs was not measured: `transcribe` and `rate` were not re-run,
and the lyric figures on the reference page rest on the 2026-12-09 songs. The wall time per song
is one observation from one ticket; across batches the evidence rules do not compare it.
