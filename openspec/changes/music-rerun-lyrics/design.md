## Context

The 2026-12-29 music re-run produced 20 new songs (`gen-083457.json`). The page for that run
left their lyric error rate unproved. `local-models eval music-generation transcribe` on
`gen-083457.json` transcribes them with Qwen3-ASR-1.7B on mlx-audio 0.6.13, and
`local-models eval music-generation rate` scores the transcripts with the 2026-12-17 rules.

## Goals / Non-Goals

**Goals:** measure the lyric error rate of the 2026-12-29 songs and record it on the re-run
page and the reference page.

**Non-Goals:** comparing the two batches; changing the script, the rating rules or the chosen
model; separating singing error from recognition error.

## Decisions

- **The figures are the re-run songs' own.** The page reports them beside the 2026-12-09
  figures without ranking the batches; the evidence rules compare across tickets only within
  one ticket.
- **The page keeps what remains unproved.** Singing and recognition error are still combined,
  and the wall-clock observation stands as before.

## Risks / Trade-offs

- The rating is deterministic over the saved transcripts, so re-running `rate` gives the same
  figures; the transcripts themselves come from one ASR run.
