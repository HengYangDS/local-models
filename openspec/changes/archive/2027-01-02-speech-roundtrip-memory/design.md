## Context

`audio_eval.py` loads Qwen3-TTS and Qwen3-ASR through mlx-audio in one process and writes TTS
and ASR rows. The multimodal embedding script logs `mx.get_peak_memory()` and
`resource.getrusage(RUSAGE_SELF).ru_maxrss` in GB the same way.

## Goals / Non-Goals

**Goals:** one `memory` row per run holding the MLX peak and the process peak RSS in GB.

**Non-Goals:** a per-phase split; changing the existing rows.

## Decisions

- **Report at the end of the run:** the MLX peak and `ru_maxrss` cover the whole process, so
  one row after the ASR loop is enough. Tests stub `mlx.core.get_peak_memory`.

## Risks / Trade-offs

The value covers TTS and ASR together; it cannot say which model used the peak.
