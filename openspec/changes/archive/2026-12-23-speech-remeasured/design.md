## Context

Eight tickets ran on 2026-12-23 between 18:54 and 19:28: recognition once, synthesis twice, and the
five alignment evaluations once each. The host admits two heavy tickets at a time.

## Goals / Non-Goals

**Goals:** say for each published speech number whether it holds on 0.6.13, and on what evidence.

**Non-Goals:** recognition under noise, which was not run again; audio understanding and music
transcription, which use the same runtime and are measured later; changing a chosen model.

## Decisions

- **Compare values where the input is the same, and only sizes where it is not.** The recordings for
  recognition and for alignment on real speech are the files of the earlier runs, so the outputs can
  be compared one by one. Synthesis gives other audio each time, so its runs and the two alignments
  on synthesized speech can only be set side by side.
- **No speed gain is claimed.** The evidence rules compare speed only inside one ticket. The pages
  give each time as a single observation.
- **The first synthesis run counts for accuracy only.** It overlapped with the recognition run of the
  same session.
- **One page for each capability.** Research is filed by capability, and a page is not updated
  after its date.

## Risks / Trade-offs

- The audio that the evaluations overwrite was copied first: the samples of 2026-12-10 and the
  synthesized speech of 2026-12-17 are under `before-20261223/`.
