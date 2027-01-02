## Context

The `memory` row holds `mx.get_peak_memory()/1e9` and `ru_maxrss/1e9` at the end of a run,
covering TTS and ASR in one process. `round-trip` (ticket 26352) and `clone-round-trip` (ticket 27751) ran on 2027-01-02 one after the other.

## Goals / Non-Goals

**Goals:** give the measured MLX peak and process peak RSS for both round-trip modes.

**Non-Goals:** a per-model split; a repeat or variance estimate.

## Decisions

- **The 6.2 GB survey figure and the new MLX peak are not compared as one measure:** the survey
  table's method is not recorded and the new value covers both models in one process.

## Risks / Trade-offs

One run each; the two runs differed in process peak RSS (3.33 against 6.32 GB).
