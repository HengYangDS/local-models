## Context

`clone-round-trip` (ticket 67418) speaks the five Chinese sentences in a voice cloned from the
4.02-second FLEURS Chinese clip of `fixtures/tts/clone-reference.json`; `round-trip` (ticket 70409) runs in the default voice, in the next ticket, with the language name now passed.

## Goals / Non-Goals

**Goals:** record what the round trip measured for the cloned voice and the default voice.

**Non-Goals:** speaker similarity; listening; other reference clips; peak memory.

## Decisions

- **Both tickets are cited, and the two are compared only on the counts:** the rounds of
  2026-12-09 and 2026-12-23 rested on the same 2.63% figure with the language left to detection.

## Risks / Trade-offs

Five sentences; one reference clip; one run each.
