## Context

The ltx-2-mlx environment was rebuilt at its current path on 2026-12-17. On 2026-12-29 the
default LTX-2.3 `generate` run was repeated and recorded on the page
`ltx-after-rebuild.md`, which left LTX-2.5, the 8-second and 16-second clips, the judge and
the listening step unproved. Eight more host tickets that day ran those steps on the same
rebuilt environment: the five generate tickets used the same weights, code commit (`fb838fb`)
and seed 42, and the judge and listen tickets used their own judge and recogniser models.

## Goals / Non-Goals

**Goals:** record every remaining re-run in the existing page with its figures, ticket and
evidence; bring the reference page's conclusion, measured observations and limits up to date;
state what remains unproved.

**Non-Goals:** changing the chosen models, the catalog or the script; comparing wall-clock time
across tickets; judging or listening to the 8-second and 16-second clips; re-running the
image-to-video, two-stage or low-RAM checks; looking at the judge's frames again by eye.

## Decisions

- **Extend the existing page, not a new file.** `ltx-after-rebuild.md` owns the 2026-12-29
  re-runs on the rebuilt environment, so the eight steps sit beside the LTX-2.3 default run.
- **Each ticket is one observation.** Following `docs/governance/evidence.md`, the page gives
  each ticket's numbers under its ticket number, keeps the two default runs in separate
  tables, and makes no comparison across tickets, including the 2026-12-09 batch and the
  separate tickets of the two 8-second clips.
- **The 8-second and 16-second clips ran the `ocean` prompt only** (`--only ocean` with
  `--frames 193` or `385`). They hold no speech clip, so the judge and the listening check do
  not apply to them.
- **The changelog keeps one entry for the re-run.** The earlier entry said LTX-2.5 and the rest
  were not re-run; it is rewritten to cover every step that was re-run, rather than adding a
  second entry that contradicts it.

## Risks / Trade-offs

- The judge's "no" answers were not checked against the frames in this re-run; the page gives
  the answers only and points to the 2026-12-09 visual check as history.
- The two 8-second clips ran in separate tickets, so the page does not compare their times.
