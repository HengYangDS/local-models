---
subject: local-models:research:speech-synthesis:2026-10-12-original-tts-source-and-controls
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/speech-synthesis.md
---

# Original Qwen3-TTS-CustomVoice source, controls and one stopped load (2026-10-12)

This page records the shortlist of the speech-synthesis role and the one native load tried for
it on 2026-10-12. No waveform was produced. The record was absorbed from
`~/projects/local-ai-evals` on 2026-12-17; its evidence is under
`build/evidence/local-ai-evals/`.

## Shortlist

- Primary: `bosonai/higgs-tts-3-4b`, revision `239f63fb7b02b1aa085f98d9efae5e35cc5523e8`,
  research and non-commercial licence. Its weights were never downloaded; that is a hold, not
  a rejection.
- Challenger: `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice`, revision
  `0c0e3051f131929182e2c023b9537f8b1c68adfe`, Apache-2.0 (catalog key
  `qwen3-tts-1-7b-customvoice`).

## Source and the one load

All thirteen original files of the Qwen challenger were verified against their Git-blob and
LFS identities, totalling 4,520,218,951 bytes. The unchanged `mlx-audio` 0.5.8 owner could
project the pinned original Qwen TTS and speech-tokenizer configuration without a declared
field mismatch.

One native load then stopped after about 9.17 seconds on the unchanged retained-headroom
guard. Raw available memory was estimated at about 31.21 GiB; subtracting the full 16 GiB
request left 15.21 GiB, below the 24 GiB retained estimate. The largest sampled process
counter was about 3.80 GiB. The owned group exited with -15 and was reaped and absent. The
loader never returned, so main and codec parameter fidelity, generation, waveform and
listening quality are unproved. The declared 16 GiB reservation is not an actual allocation,
and no OOM was observed.

## Saved-artifact controls and the listening rubric

The four preset-voice samples are kept as a shared fixture, `fixtures/tts/reference.json`:
neutral and cheerful Chinese with the voice Vivian, neutral and cheerful English with the
voice Ryan, the same text and voice within each pair, no cloned voice. The fixture records the
model and revision above, seed 7, sampler settings, a 256-token pilot bound, mono PCM16 at
24 kHz, artifact limits (clip threshold 32760, at most 0.001 clipped samples, duration 1 to 20
seconds, minimum RMS 160) and the listening rubric: acceptance, intelligibility, naturalness
and style control. Twelve focused controls exercised the saved-artifact checks; no
model-produced WAV exists. Signal validity and receipt consistency do not prove native
generation, the applied seed, EOS, naturalness or style control.

Two proved nonresumable partial downloads, totalling 2,254,267,262 bytes, and the empty load
work directory were retired with hash, owner and absence evidence.

Evidence: `build/evidence/local-ai-evals/20261012T1228-tts-original-source-decision/` (source
and decision) and `build/evidence/local-ai-evals/20261012T1250-tts-pipeline-controls/`
(controls, acquisition and the load).

## Limits

One load attempt, stopped by a resource guard, is not a measurement of this checkpoint.
The sample declarations and the listening rubric are controls for a future run, not a result.
The host's chosen synthesis model is the mlx-community conversion measured separately on
2026-12-09; see the [reference page](../../reference/capabilities/speech-synthesis.md).
