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
(`fb838fb`) and seed 42 are the same as the [2026-12-09 batch](ltx.md). Four more tickets on
2026-12-30 ran image to video, two-stage and low-RAM checks, and seven more that day ran the
judge on the 8-second, 16-second and 2026-12-30 clips.

## Default generate run

The default `generate` run is the six prompts at 768×512, the first prompt repeated with the
same seed, then the first prompt at 1280×704, all at 97 frames and 24 fps (4.04 s).

LTX-2.3 used pack `69f8f11` and the Gemma 3 12B 4-bit text encoder `86cc6a8`; LTX-2.5 used
pack `746ca9a` and its in-pack Gemma-4 text encoder. Both used the distilled pipeline. Each
run has its own ticket, reported below.

LTX-2.3, ticket 3319:

| Measure                    | 768×512 (6 clips, then the repeat) | 1280×704 (1 clip) |
| -------------------------- | ---------------------------------- | ----------------- |
| Time per clip              | 51.4–94.7 s; repeat 88.5 s         | 144.0 s           |
| Peak memory footprint      | 25.73–25.74 GB                     | 28.04 GB          |
| Maximum resident set size  | 21.49–22.52 GB                     | 22.51 GB          |
| Duration                   | 4.04 s                             | 4.04 s            |
| Swap in use during the run | 15,831–15,889 MiB                  | 15,889 MiB        |

LTX-2.5, ticket 95230:

| Measure                    | 768×512 (6 clips, then the repeat) | 1280×704 (1 clip) |
| -------------------------- | ---------------------------------- | ----------------- |
| Time per clip              | 55.0–89.3 s; repeat 55.0 s         | 151.8 s           |
| Peak memory footprint      | 25.79–25.80 GB                     | 28.02 GB          |
| Maximum resident set size  | 16.36–21.15 GB                     | 21.47 GB          |
| Duration                   | 4.04 s                             | 4.04 s            |
| Swap in use during the run | 8,612.9–8,635.7 MiB                | 8,635.7 MiB       |

In both runs the repeated clip has the same sha256 as the first clip: LTX-2.3 `ocean` and
`ocean-repeat` (`669affc6…`), LTX-2.5 `v25-ocean` and `v25-ocean-repeat` (`d4ec7d46…`). With
LTX-2.3 this makes a fourth repeat of the same file (three in the 2026-12-09 batch); LTX-2.5
had not been checked for this before.

## 8-second and 16-second clips

Each was run with `--only ocean`, one clip per host ticket at 768×512: `--frames 193` for
8 seconds and `--frames 385` for 16 seconds. The figures are one ticket each and are not
compared.

- LTX-2.3, 8 s, ticket 45247: 95.8 s, peak 27.38 GB, maximum RSS 21.29 GB, swap peak
  8,635.7 MiB, duration 8.04 s, file `193f-ocean.mp4`.
- LTX-2.5, 8 s, ticket 60850: 98.4 s, peak 27.20 GB, maximum RSS 21.50 GB, swap peak
  8,619.7 MiB, duration 8.04 s, file `v25-193f-ocean.mp4`.
- LTX-2.5, 16 s, ticket 73708: 253.9 s, peak 31.06 GB, maximum RSS 21.13 GB, swap peak
  8,619.7 MiB, duration 16.04 s, file `v25-385f-ocean.mp4`.

The `ocean` prompt has no speech, so the listening check does not apply; the judge was run on
them on 2026-12-30 (see below).

## Image to video, two-stage and low-RAM

On 2026-12-30 four more host tickets ran the checks that the 2026-12-29 re-run left out, on
the same rebuilt environment and with the same weights, code commit (`fb838fb`) and seed 42.

**Image to video.** The first frame of `ocean` (`build/evidence/video/out/i2v-start.png`,
768×512) as the starting image, `--image PATH 0 1.0`, the same prompt as text to video, one
clip for each model:

- LTX-2.3, ticket 73691: 61.0 s, peak 29.18 GB, maximum RSS 11.73 GB, swap peak 1,728.9 MiB,
  duration 4.04 s, file `i2v-ocean.mp4`.
- LTX-2.5, ticket 95518: 57.5 s, peak 28.68 GB, maximum RSS 20.93 GB, swap peak 1,728.9 MiB,
  duration 4.04 s, file `i2v-v25-ocean.mp4`.

Comparing frame 0 with the starting image gives a PSNR of 38.5 dB (LTX-2.3) and 41.1 dB
(LTX-2.5) and a mean absolute difference of 2.1 and 1.6 (0–255), the same rounded figures as
the 2026-12-09 batch: both kept the starting image as the first frame.

**Two-stage.** LTX-2.5, one 4-second 768×512 clip (`ocean`). Each run below is a separate
ticket or batch and one observation.

- Ticket 10682, default loading: 247.6 s, peak 31.93 GB, maximum RSS 21.50 GB, swap peak
  1,728.9 MiB, exit 0, file `two-stage-v25-ocean.mp4`. The 2026-12-09 run with the same
  settings was stopped for memory pressure (level 2) at 20.2 s with no frames produced; swap
  in use was 4,636.9 MiB then and 1,728.9 MiB in this run.
- Ticket 60620, with `--low-ram` (`low_ram` true in the start event): 363.5 s, peak 23.93 GB,
  maximum RSS 20.97 GB, swap peak 1,728.9 MiB, exit 0, file `lowram-two-stage-v25-ocean.mp4`.
  The 2026-12-09 `--low-ram` run was a separate ticket (413.2 s at 23.88 GB peak).

**Visual check of the judge's tiles.** For the 2026-12-29 judge answers I rebuilt the
four-frame tiles (15/40/65/90% of each clip, 2×2) for the clips with a "no" answer: `ocean`,
`dog`, `ocean-hd` and `sign` (the repeat clip has the same sha256 as `ocean`). The ocean,
ocean-repeat and ocean-hd tiles show waves with white foam, a sandy beach and warm low golden
light; the 2.5 sign tiles show a glowing red neon "OPEN" sign at night. I judge the "no"
answers to those questions wrong: 4 of the 5 "no" answers for LTX-2.3 (two on `ocean` and two
on `ocean-repeat`) and 7 of the 8 for LTX-2.5 (two on `ocean`, two on `ocean-repeat`, two on
`ocean-hd` and one on `sign`). The remaining "no" in each run is the dog's fur colour: both
dogs are light golden retrievers, pale cream-gold in the LTX-2.3 clip and golden with a
lighter chest in the LTX-2.5 clip; I leave it as a strict call. The tiles are
`build/evidence/video/out/review-23-ocean.png`, `review-23-dog.png`, `review-25-ocean.png`,
`review-25-dog.png`, `review-25-sign.png` and `review-25-ocean-hd.png`.

## Vision judge

The local judge `qwen4:35b-a3b-q4_K_M` answered three yes/no questions per clip from four
frames and the same questions about another prompt's clip as a control, on both default runs.

| Model   | Own "yes" | Control "yes" |
| ------- | --------- | ------------- |
| LTX-2.3 | 19/24     | 2/24          |
| LTX-2.5 | 16/24     | 1/24          |

LTX-2.3's five "no" answers are two on `ocean`, one on `dog` (the fur colour) and two on
`ocean-repeat`; its two control "yes" answers are in the `pour` row's control, which is the
`sign` clip. LTX-2.5's eight "no" answers are two on `ocean`, one on `dog`, one on `sign`, two
on `ocean-repeat` and two on `ocean-hd`; its one control "yes" answer is in the `pour` row's
control, on the `sign` clip. The tiles were looked at by eye on 2026-12-30; the section above
records what the check found, and the [2026-12-09 page](ltx.md) records that batch's check.

## Judge on the 8-, 16-second and 2026-12-30 clips

On 2026-12-30 the same judge `qwen4:35b-a3b-q4_K_M` and the same three `ocean` questions were
run on the three single-clip reports of 2026-12-29 and the four of 2026-12-30, each in its own
ticket. Each report holds only the `ocean` clip, so there is no control clip and the control
answers are 0/0.

| Clip                               | Report                     | Judge report                 | Own "yes" |
| ---------------------------------- | -------------------------- | ---------------------------- | --------- |
| LTX-2.3 8 s, `193f-ocean.mp4`      | `gen-20261229-130712.json` | `judge-20261229-130712.json` | 2/3       |
| LTX-2.5 8 s, `v25-193f-ocean.mp4`  | `gen-20261229-130901.json` | `judge-20261229-130901.json` | 2/3       |
| LTX-2.5 16 s, `v25-385f-ocean.mp4` | `gen-20261229-131249.json` | `judge-20261229-131249.json` | 2/3       |
| LTX-2.3 image to video             | `gen-20261230-021419.json` | `judge-20261230-021419.json` | 3/3       |
| LTX-2.5 image to video             | `gen-20261230-021648.json` | `judge-20261230-021648.json` | 1/3       |
| LTX-2.5 two-stage                  | `gen-20261230-021816.json` | `judge-20261230-021816.json` | 2/3       |
| LTX-2.5 two-stage `--low-ram`      | `gen-20261230-022314.json` | `judge-20261230-022314.json` | 3/3       |

**Visual check.** I built the four-frame tiles (15/40/65/90% of each clip, 2×2) for these
seven clips on 2026-12-30 and looked at them: all seven show waves with white foam on a sandy
beach in warm golden light. The judge's "no" answers to those questions are wrong by that
look; the "yes" answers agree. The tiles are `review-8s-23-ocean.png`, `review-8s-25-ocean.png`,
`review-16s-25-ocean.png`, `review-i2v-23-ocean.png`, `review-i2v-25-ocean.png`,
`review-ts-25-ocean.png` and `review-lowram-25-ocean.png`.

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

The four tickets of 2026-12-30, same clock and format:

| Step                          | Report                     | Ticket | Queued   | Admitted | Released | In the slot |
| ----------------------------- | -------------------------- | ------ | -------- | -------- | -------- | ----------- |
| LTX-2.3 image to video        | `gen-20261230-021419.json` | 73691  | 10:13:44 | 10:14:19 | 10:15:20 | 1 min 1 s   |
| LTX-2.5 image to video        | `gen-20261230-021648.json` | 95518  | 10:16:08 | 10:16:48 | 10:17:46 | 58 s        |
| LTX-2.5 two-stage             | `gen-20261230-021816.json` | 10682  | 10:18:16 | 10:18:16 | 10:22:24 | 4 min 8 s   |
| LTX-2.5 two-stage `--low-ram` | `gen-20261230-022314.json` | 60620  | 10:23:14 | 10:23:14 | 10:29:18 | 6 min 4 s   |

The seven judge tickets of 2026-12-30, same clock and format:

| Step                            | Report                       | Ticket | Queued   | Admitted | Released | In the slot |
| ------------------------------- | ---------------------------- | ------ | -------- | -------- | -------- | ----------- |
| Judge on LTX-2.3 8 s            | `judge-20261229-130712.json` | 48576  | 18:28:45 | 18:29:31 | 18:29:46 | 15 s        |
| Judge on LTX-2.5 8 s            | `judge-20261229-130901.json` | 70058  | 18:29:49 | 18:30:09 | 18:30:20 | 11 s        |
| Judge on LTX-2.5 16 s           | `judge-20261229-131249.json` | 76305  | 18:30:23 | 18:32:33 | 18:32:47 | 14 s        |
| Judge on LTX-2.3 image to video | `judge-20261230-021419.json` | 99582  | 18:32:50 | 18:32:55 | 18:33:06 | 11 s        |
| Judge on LTX-2.5 image to video | `judge-20261230-021648.json` | 6258   | 18:33:08 | 18:33:08 | 18:33:20 | 12 s        |
| Judge on LTX-2.5 two-stage      | `judge-20261230-021816.json` | 10300  | 18:33:23 | 18:33:28 | 18:33:39 | 11 s        |
| Judge on LTX-2.5 low-RAM        | `judge-20261230-022314.json` | 17275  | 18:33:42 | 18:33:42 | 18:33:54 | 12 s        |

## Evidence

- Reports: the nine 2026-12-29 files, the four 2026-12-30 files and the seven judge files
  named in the tables above, under `build/evidence/video/out/`. The default runs wrote
  `ocean`, `dog`, `hutong`, `pour`, `sign`, `speaker`, `ocean-repeat` and `ocean-hd` (`v25-`
  prefixed for LTX-2.5); the 8-second
  and 16-second runs wrote `193f-ocean.mp4`, `v25-193f-ocean.mp4` and `v25-385f-ocean.mp4`;
  the 2026-12-30 runs wrote `i2v-ocean.mp4`, `i2v-v25-ocean.mp4`, `two-stage-v25-ocean.mp4`
  and `lowram-two-stage-v25-ocean.mp4`, from the starting image `i2v-start.png`; the visual
  check tiles are the thirteen `review-*.png` files named above, in the same directory.
- Ticket logs and output: `build/evidence/video/rerun-20261229.log`, `rerun-25-20261229.log`,
  `rerun-8s-23-20261229.log`, `rerun-8s-25-20261229.log`, `rerun-16s-25-20261229.log`,
  `rerun-judge-23-20261229.log`, `rerun-judge-25-20261229.log`,
  `rerun-listen-23-20261229.log`, `rerun-listen-25-20261229.log`,
  `rerun-i2v-23-20261230.log`, `rerun-i2v-25-20261230.log`, `rerun-ts-25-20261230.log`,
  `rerun-ts-lowram-25-20261230.log`, `judge-8s-23-20261230.log`, `judge-8s-25-20261230.log`,
  `judge-16s-25-20261230.log`, `judge-i2v-23-20261230.log`, `judge-i2v-25-20261230.log`,
  `judge-ts-25-20261230.log` and `judge-ts-lowram-25-20261230.log`, each with a `.log.out`.
- The 2026-12-09 batch the page repeats: `build/evidence/video/out/gen-123953.json` and the
  other reports of that date, with the same weights and code commit. The batches ran in
  different tickets, so the evidence rules do not compare their wall-clock times.

## Unproved

- The wall time per clip is one observation from one ticket; the page does not compare it with
  the 2026-12-09 batch or across tickets, the two 8-second clips included.
- The visual check is my judgement from the four-frame tiles, not a second model or a metric;
  the dog's fur colour stays a strict call.
- The two-stage default-loading result differs from 2026-12-09 (247.6 s completed here;
  stopped for memory pressure at 20.2 s then); the swap in use differed, and the page does not
  attribute the difference.
- The 8-second and 16-second clips and the 2026-12-30 image-to-video and two-stage clips hold
  only the `ocean` prompt, which has no speech, so the listening check does not apply to them.
  The judge had no control clip on these single-clip reports.
