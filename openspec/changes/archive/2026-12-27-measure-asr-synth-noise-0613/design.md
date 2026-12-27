## Context

The 2026-12-09 page records five Chinese sentences synthesized by the TTS round trip, mixed with
white noise at 20, 10 and 5 dB (noise generated first, its RMS measured, scaled to the target),
and recognized by Qwen3-ASR-0.6B: 2.63% clean, 2.63% at 20 and 10 dB, 4.39% at 5 dB. The TTS
round trip and the 100-sentence noise set were repeated on mlx-audio 0.6.13 on 2026-12-23, but
the five-sentence white-noise check was not. No evaluation makes it: the mixes
sit in `build/evidence/noisy/` from 2026-12-09 and the script that made them is gone.

## Goals / Non-Goals

**Goals:** one declared, repeatable evaluation for the five-sentence white-noise check; one run on
mlx-audio 0.6.13; the reference page and runtime comment no longer list it as not repeated.

**Non-Goals:** changing the chosen ASR or TTS model; new noise kinds; the 1.7B recognizer (the
2026-12-09 table was 0.6B only); re-running the model-free `onsets` check.

## Decisions

- **A new script in speech-recognition, not an option on `asr_noise.py`.** `asr_noise.py` fixes
  human FLEURS speech and four noise kinds; this check fixes five synthesized sentences and
  white noise only. The mixing rule (`mix` in `asr_noise.py`) is reused by import.
- **Synthesize inside the run.** The 2026-12-09 mixes came from that day's TTS audio; a repeat on
  0.6.13 makes its own audio with the same voice, so one ticket holds synthesis, mixing and
  recognition.
- **Keep the 2026-12-09 scoring.** Character error rate after removing punctuation, as
  `audio_eval.py` scores the round trip; the 12-09 table quotes raw rates only.
- **Declare it `heavy=True`.** It loads the TTS and ASR models on the GPU.

## Risks / Trade-offs

- Five sentences in one voice: one differing character moves the rate by 0.88 points; the page
  reports each condition's differing characters, not only the rate.
- The TTS makes different audio each run; the page states the audio differs from 2026-12-09 and
  compares only the rates and the differing characters.

## Survey

`tool-survey "合成语音加白噪声的中文语音识别字错率复测"` on 2026-12-27 found no installed skill,
library skill, CLI or tool covering the check. The mixing rule and the scoring are imported from
`asr_noise.py` rather than rewritten; the recognizer's path comes from `paths.tool_cache` and the
voice from the catalog's pinned snapshot, not from another script or a bare Hub id.
