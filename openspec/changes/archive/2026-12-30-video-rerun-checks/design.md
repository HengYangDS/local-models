## Context

The ltx-2-mlx environment was rebuilt at its current path on 2026-12-17. The 2026-12-29
re-runs recorded on `ltx-after-rebuild.md` left three checks unproved: image to video, the
two-stage pipeline, and `--low-ram`; and the judge's frames were not looked at. On 2026-12-30
four host tickets ran the first three with the same weights, code commit (`fb838fb`) and seed
42, all exited 0, and a visual check rebuilt the four-frame tiles of the clips with a "no"
answer.

## Goals / Non-Goals

**Goals:** record the four runs and the visual check in the existing page with their tickets
and evidence; update the reference page's measured and limits sections; add the changelog note.

**Non-Goals:** changing the chosen models, the catalog or the script; comparing wall-clock
time across tickets; an objective image-quality metric; judging the two-stage clip.

## Decisions

- **Extend the existing page, not a new file.** `ltx-after-rebuild.md` owns the re-runs on the
  rebuilt environment.
- **Each ticket is one observation.** The two-stage default-loading run completed on 2026-12-30
  in 247.6 s at 31.93 GB peak, while on 2026-12-09 the same settings were stopped for memory
  pressure at 20.2 s; the page reports both and the swap reading each time (4,636.9 MiB then,
  1,728.9 MiB now) without claiming a cause.
- **The visual check states its basis.** The tiles are rebuilt with the judge's own frame
  shares (15/40/65/90%, 2×2), and the result is my judgement, not a second model or a metric.

## Risks / Trade-offs

- The visual check is one person's judgement; the dog's fur colour stays a strict call.
