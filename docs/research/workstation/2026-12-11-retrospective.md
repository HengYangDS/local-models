---
subject: local-models:research:workstation:2026-12-11-retrospective
role: history
state: canonical
relations: {}
---

# Retrospective of 2026-12-11: qwen4-bench (local model survey)

This page is the daily retrospective of 2026-12-11, written that day by the agent working in the repository then called qwen4-bench; "I" is that agent and "the owner" is the repository's owner. It is translated from the Chinese original, which is in git history at `docs/retro/2026-12-11.md`, and its content is left as it stood on that day.

## Goal and result

The goal was to give "video generation" local numbers for the latest generation, LTX-2.5, so that every generative category (image, music, video) had measurements. The goal was met: generation of eight LTX-2.5 clips, on-topic judging and the speech check were all complete, the 4-second and the 8-second durations both had a back-to-back comparison in one ticket, and the numbers were written into the "video generation" section of the 2026-12-09 survey report, now [the LTX video generation page](../video-generation/2026-12-09-ltx.md).

## Facts and evidence

- Weights: `dgrauet/ltx-2.5-mlx-q8` revision `746ca9a`, 25 files, 45.2 GB; the per-file sha256 check passed 25/25 (`video/weights/ltx25-fetch-done.json`).
- Generation: all 8 clips exited 0; at 768×512 each clip took 71.1–82.4 s, at 1280×704 201.9 s; peak memory 25.7–28.0 GB; swap did not grow (`video/out/gen-095535.json`). This batch ran at 09:43 with filmkit in the queue at the same time, so its wall-clock times are not compared across batches.
- Reproducibility: two renders with the same seed gave mp4 files with identical sha256 (`d4ec7d46…`).
- On topic: the Qwen4 judge gave 16/24, the control 1/24; visual inspection overturned 7 of its "no" answers (`video/out/judge-095535.json`, grids `ocean-grid-25.png`, `sign-grid-25.png`).
- Speech: Qwen3-ASR-1.7B transcribed the video's audio track, and "Good morning, everyone." came out word for word (`video/out/listen-095535.json`).
- Back to back in one ticket (the two generations): 4 s at 768×512, wall clock 2.3 109.1 s, 2.5 81.7 s; 8 s 102.7 / 102.2 s; 1280×704 137.9 / 142.2 s. Per step of the second stage the two generations were equal at all three sizes (7.1/7.0, 14.0/13.9, 21.0/21.0 s); first-stage steps took 2.5–4.6 s each, where ±1 second of noise outweighed any difference (`video/gen-8s-1.log`, `gen-4s-rerun.log`, `gen-hd-rerun.log`).
- Image to video: from the same starting image, 2.3 took 80.7 s with a peak of 29.13 GB; 2.5 took 82.4 s with a peak of 28.64 GB; the PSNR of the first frame against the starting image was 38.5 / 41.1 dB (`video/out/i2v-*.mp4`, `gen-123953.json`, `gen-124116.json`).
- 16 seconds: one 2.5 clip of 385 frames, 234.5 s, peak 31.04 GB, swap did not grow, pressure stayed at 1 throughout; the second stage took 42.7 s per step, 3.1 times the 8-second clip (`video/gen-16s-1.log`).
- Wall-clock variation: 2.3's 4-second clips took 49.1–54.6 s in the first batch and 109.1 s in a rerun with the same parameters; the difference was in loading from disk (text tower 3.4 → 16.5 s, transformer 1.8 → 12.5 s).

## Root causes and corrections

- **The main mistake of this round**: I took "the LICENSE can be downloaded" to mean "the mirror repository has granted access", and the consent link I gave pointed to Lightricks's official repository instead of the `dgrauet` mirror; as a result the first bulk download made 0 progress and 23 files were missing. Correction: access is probed with the smallest weight file (`quantize_config.json`); the probe retried every two minutes and, once access was granted, downloaded everything automatically and verified it. The conclusion is recorded in the memory `huggingface-gated-repo-per-repo.md`.
- **A CLI argument not passed on**: `--image` was added to `gen`, but `main` still called `generate` with the old signature, so the first I2V ticket actually ran text-to-video and overwrote `ocean.mp4`, `v25-ocean.mp4` and the logs of the same name. Correction: fix the call first, then use `--only __none__` (no model loaded) to verify that the argument really reaches `generate`, then rerun to restore the files and run the real I2V.
- **The cross-batch comparison did not hold**: at first 2.5's 09:43 batch was compared with an earlier 2.3 batch, giving "2.5 is 45–65% slower". The two generations running at almost the same speed on the 8-second clip raised doubt, and a back-to-back rerun in one ticket overturned it: per-step time was the same for both generations, and the gap came from concurrency and the disk cache. The report now uses the numbers from one ticket and notes that the old conclusion is void.
- **The watchdog read only swap (pointed out by the keeper)**: the watchdog in `video_eval.py` stopped a run only when swap reached 32 GiB, and 32 GiB is the entry line of rule 9; at 16:52 that day, when the pressure level reached 2, swap was only about 15 GB. Correction: the watchdog also reads `kern.memorystatus_vm_pressure_level`, stops at 2, and records `kill_reason` in the result. The 16-second ticket started on the old code, so for that clip the pressure was instead monitored by hand, read every 5 seconds, and stayed at 1 throughout.
- **How to use the judge numbers**: 16/24 and 21/24 cannot be compared directly; the visual check is recorded in the report so that the next round does not take a low judge score for a drop in picture quality.

## Unproved

- The source of the speed variation was explained only indirectly through loading times; no experiment controlled the disk cache on its own.
- Clips longer than 8 seconds, image to video, the `--two-stage` high-quality flow and Wan 2.2 were not tested.
- Picture and sound quality have no objective measure; on-topic judging used only 6 prompts and one judge model.

## Next steps

No gap must be filled; what remains are variants on demand (longer clips, I2V, two-stage). Wan 2.2 stays deferred.
