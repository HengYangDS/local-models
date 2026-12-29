## Context

The ace-step interpreter under `build/evidence/music/ACE-Step-1.5/.venv` was rebuilt at its
current path on 2026-12-17, after the 2026-12-09 batch of 20 songs; the reference page kept
that as an unproved limit. On 2026-12-29 `local-models eval music-generation generate` ran
the same 20 examples again, with the same weights revision, code commit, seed and settings,
in one host ticket.

## Goals / Non-Goals

**Goals:** record the re-run in a dated research page, update the reference page's unproved
note, and keep a re-run from leaving an untracked cache in the repository root.

**Non-Goals:** transcribing or rating the new songs; changing the chosen model, the script or
the 2026-12-09 figures; comparing wall-clock time across the two tickets.

## Decisions

- **The new figures are a single observation, not a comparison.** The evidence rules compare
  wall-clock time only within one ticket, so the page reports the 2026-12-29 numbers alone
  and names the 2026-12-09 batch only to show the same weights and settings were used.
- **The page states what matched and what did not.** All 20 songs were generated, durations
  matched each request as in 2026-12-09, peak memory ranges are the same, and the load was
  18.6 s against 21.8 s; the wall time per song was 20.0 to 62.3 s against 20.6 to 35.4 s.
- **`/.cache/` is ignored at the root.** ACE-Step writes its progress cache under the
  project root the run starts in; ignoring the directory keeps the tree clean without
  changing the evaluation.

## Risks / Trade-offs

- The lyric error rate of the new songs is not measured: transcription and rating were not
  re-run, and the 2026-12-09 lyric figures rest on that batch's songs.
