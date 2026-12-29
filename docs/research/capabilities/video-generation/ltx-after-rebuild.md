---
subject: local-models:research:video-generation:ltx-after-rebuild
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/video-generation.md
---

# Video generation on the rebuilt ltx-2-mlx environment (2026-12-29)

The default `generate` run of the video-generation evaluation was repeated on the ltx-2-mlx
environment rebuilt at its current path on 2026-12-17: LTX-2.3, distilled pipeline, the six
prompts at 768×512, the first prompt repeated with the same seed, then the first prompt at
1280×704. The weights (pack `69f8f11`), text encoder (Gemma 3 12B 4-bit `86cc6a8`), code commit
(`fb838fb`), seed 42 and 97 frames at 24 fps (4.04 s) are the same as the [2026-12-09
batch](ltx.md). All 8 clips exited 0 and none was stopped for swap.

| Measure                    | 768×512 (6 clips, then the repeat) | 1280×704 (1 clip) |
| -------------------------- | ---------------------------------- | ----------------- |
| Time per clip              | 51.4–94.7 s; repeat 88.5 s         | 144.0 s           |
| Peak memory footprint      | 25.73–25.74 GB                     | 28.04 GB          |
| Maximum resident set size  | 21.49–22.52 GB                     | 22.51 GB          |
| Duration                   | 4.04 s                             | 4.04 s            |
| Swap in use during the run | 15,831–15,889 MiB                  | 15,889 MiB        |

The repeated clip `ocean-repeat` has the same sha256 as `ocean`
(`build/evidence/video/out/ocean.mp4` and `ocean-repeat.mp4`), so the same seed reproduced the
same file once more.

## How it was run

`local-models eval video-generation generate` with no options, in host ticket 3319: queued and
admitted at 17:48:09 and released at 17:58:51 (UTC+8), 10 min 42 s in the slot, exit 0. The precheck was `local-models doctor`.

## Evidence

- Report: `build/evidence/video/out/gen-20261229-094809.json`; the 8 clips are
  `ocean`, `dog`, `hutong`, `pour`, `sign`, `speaker`, `ocean-repeat` and `ocean-hd` under
  `build/evidence/video/out/`.
- Ticket log and output: `build/evidence/video/rerun-20261229.log` and `rerun-20261229.log.out`.
- The 2026-12-09 batch it repeats: `build/evidence/video/out/gen-123953.json` and the other
  reports of that date, with the same weights and code commit. The two batches ran in different
  tickets, so the evidence rules do not compare their wall-clock times.

## Unproved

LTX-2.5, the 8-second and 16-second clips, the judge and the listening step were not re-run.
The wall time per clip is one observation from one ticket; the page does not compare it with
the 2026-12-09 batch.
