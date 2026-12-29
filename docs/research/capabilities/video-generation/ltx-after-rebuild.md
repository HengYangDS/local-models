---
subject: local-models:research:video-generation:ltx-after-rebuild
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/video-generation.md
---

# Video generation on the rebuilt ltx-2-mlx environment (2026-12-29)

The video-generation evaluation was run again on the ltx-2-mlx environment rebuilt at its
current path on 2026-12-17, in nine host tickets on 2026-12-29: the default `generate` run
with LTX-2.3 and with LTX-2.5, the 8-second clip with each model, the 16-second clip with
LTX-2.5, the vision judge on both default runs and the listening check on both default runs.
All clips exited 0 and none was stopped for swap. Weights, text encoder, code commit
(`fb838fb`) and seed 42 are the same as the [2026-12-09 batch](ltx.md).

## Default generate run

The default `generate` run is the six prompts at 768×512, the first prompt repeated with the
same seed, then the first prompt at 1280×704, all at 97 frames and 24 fps (4.04 s).

LTX-2.3 used pack `69f8f11` and the Gemma 3 12B 4-bit text encoder `86cc6a8`; LTX-2.5 used
pack `746ca9a` and its in-pack Gemma-4 text encoder. Both used the distilled pipeline.

| Measure                    | LTX-2.3 768×512 (6 clips, then the repeat) | LTX-2.3 1280×704 (1 clip) | LTX-2.5 768×512 (6 clips, then the repeat) | LTX-2.5 1280×704 (1 clip) |
| -------------------------- | ------------------------------------------ | ------------------------- | ------------------------------------------ | ------------------------- |
| Time per clip              | 51.4–94.7 s; repeat 88.5 s                 | 144.0 s                   | 55.0–89.3 s; repeat 55.0 s                 | 151.8 s                   |
| Peak memory footprint      | 25.73–25.74 GB                             | 28.04 GB                  | 25.79–25.80 GB                             | 28.02 GB                  |
| Maximum resident set size  | 21.49–22.52 GB                             | 22.51 GB                  | 16.36–21.15 GB                             | 21.47 GB                  |
| Duration                   | 4.04 s                                     | 4.04 s                    | 4.04 s                                     | 4.04 s                    |
| Swap in use during the run | 15,831–15,889 MiB                          | 15,889 MiB                | 8,612.9–8,635.7 MiB                        | 8,635.7 MiB               |

In both runs the repeated clip has the same sha256 as the first clip: LTX-2.3 `ocean` and
`ocean-repeat` (`669affc6…`), LTX-2.5 `v25-ocean` and `v25-ocean-repeat` (`d4ec7d46…`). With
LTX-2.3 this makes a fourth repeat of the same file (three in the 2026-12-09 batch); LTX-2.5
had not been checked for this before.

## 8-second and 16-second clips

Each was run with `--only ocean`, one clip per host ticket at 768×512: `--frames 193` for
8 seconds and `--frames 385` for 16 seconds.

| Clip          | Model   | Time    | Peak footprint | Maximum RSS | Swap peak   | Duration | File                 |
| ------------- | ------- | ------- | -------------- | ----------- | ----------- | -------- | -------------------- |
| 8 s, `ocean`  | LTX-2.3 | 95.8 s  | 27.38 GB       | 21.29 GB    | 8,635.7 MiB | 8.04 s   | `193f-ocean.mp4`     |
| 8 s, `ocean`  | LTX-2.5 | 98.4 s  | 27.20 GB       | 21.50 GB    | 8,619.7 MiB | 8.04 s   | `v25-193f-ocean.mp4` |
| 16 s, `ocean` | LTX-2.5 | 253.9 s | 31.06 GB       | 21.13 GB    | 8,619.7 MiB | 16.04 s  | `v25-385f-ocean.mp4` |

The two 8-second clips ran in separate tickets, so the page does not compare their times. The
`ocean` prompt has no speech, so the listening check does not apply, and the judge was not
run on these clips.

## Vision judge

The local judge `qwen4:35b-a3b-q4_K_M` answered three yes/no questions per clip from four
frames and the same questions about another prompt's clip as a control, on both default runs.

| Model   | Own "yes" | Control "yes" |
| ------- | --------- | ------------- |
| LTX-2.3 | 19/24     | 2/24          |
| LTX-2.5 | 16/24     | 1/24          |

LTX-2.3's five "no" answers are two on `ocean`, one on `dog` (the fur colour) and two on
`ocean-repeat`; its two control "yes" answers are on `pour`. LTX-2.5's eight "no" answers are
two on `ocean`, one on `dog`, one on `sign`, two on `ocean-repeat` and two on `ocean-hd`; its
one control "yes" answer is on `pour`. The frames were not looked at by eye in this re-run;
the [2026-12-09 page](ltx.md) records the visual check of that batch.

## Listening

The `speaker` clip asked for "Good morning, everyone.". Qwen3-ASR-1.7B
(`qwen3-asr-1.7b-bf16`) transcribed the clip's own audio track word for word for both models:
LTX-2.3 at RMS 0.0734 and LTX-2.5 at RMS 0.1558, every word heard in both.

## How it was run

Each step ran as `local-models eval video-generation <step>` in one host ticket, with
`local-models doctor` as the precheck. Times are UTC+8.

| Step                       | Report                        | Ticket | Queued   | Admitted | Released | In the slot |
| -------------------------- | ----------------------------- | ------ | -------- | -------- | -------- | ----------- |
| LTX-2.3 default `generate` | `gen-20261229-094809.json`    | 3319   | 17:48:09 | 17:48:09 | 17:58:51 | 10 min 42 s |
| LTX-2.5 default `generate` | `gen-20261229-125516.json`    | 95230  | 20:54:06 | 20:55:16 | 21:05:20 | 10 min 4 s  |
| LTX-2.3 8 s                | `gen-20261229-130712.json`    | 45247  | 21:07:12 | 21:07:12 | 21:08:48 | 1 min 36 s  |
| LTX-2.5 8 s                | `gen-20261229-130901.json`    | 60850  | 21:09:01 | 21:09:01 | 21:10:40 | 1 min 39 s  |
| LTX-2.5 16 s               | `gen-20261229-131249.json`    | 73708  | 21:10:59 | 21:12:49 | 21:17:03 | 4 min 14 s  |
| Judge on LTX-2.3           | `judge-20261229-094809.json`  | 46674  | 21:17:33 | 21:17:33 | 21:19:49 | 2 min 16 s  |
| Judge on LTX-2.5           | `judge-20261229-125516.json`  | 67340  | 21:20:09 | 21:23:49 | 21:25:30 | 1 min 41 s  |
| Listen on LTX-2.3          | `listen-20261229-094809.json` | 35378  | 21:27:23 | 22:00:44 | 22:00:46 | 2 s         |
| Listen on LTX-2.5          | `listen-20261229-125516.json` | 85214  | 22:01:44 | 22:19:05 | 22:19:07 | 2 s         |

## Evidence

- Reports: the nine files named in the table above, under `build/evidence/video/out/`. The
  default runs wrote `ocean`, `dog`, `hutong`, `pour`, `sign`, `speaker`, `ocean-repeat` and
  `ocean-hd` (`v25-` prefixed for LTX-2.5); the 8-second and 16-second runs wrote
  `193f-ocean.mp4`, `v25-193f-ocean.mp4` and `v25-385f-ocean.mp4` in the same directory.
- Ticket logs and output: `build/evidence/video/rerun-20261229.log`, `rerun-25-20261229.log`,
  `rerun-8s-23-20261229.log`, `rerun-8s-25-20261229.log`, `rerun-16s-25-20261229.log`,
  `rerun-judge-23-20261229.log`, `rerun-judge-25-20261229.log`,
  `rerun-listen-23-20261229.log` and `rerun-listen-25-20261229.log`, each with a `.log.out`.
- The 2026-12-09 batch the page repeats: `build/evidence/video/out/gen-123953.json` and the
  other reports of that date, with the same weights and code commit. The two batches ran in
  different tickets, so the evidence rules do not compare their wall-clock times.

## Unproved

- The wall time per clip is one observation from one ticket; the page does not compare it with
  the 2026-12-09 batch or across tickets, the two 8-second clips included.
- The judge's answers were not checked against the frames in this re-run.
- The 8-second and 16-second clips were not judged or listened to: they hold only the `ocean`
  prompt, which has no speech.
- The image-to-video, two-stage and low-RAM checks were not re-run after the rebuild.
