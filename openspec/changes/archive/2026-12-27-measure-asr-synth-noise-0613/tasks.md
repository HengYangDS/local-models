## 1. Measure

- [x] 1.1 Add `asr_synth_noise.py` and declare it as `synth-noise` (ticket, mlx-audio) in the
      speech-recognition evaluations, with a test; done when `local-models eval speech-recognition`
      lists it and the test passes.
- [x] 1.2 Run `local-models eval speech-recognition synth-noise` on mlx-audio 0.6.13 in a host
      ticket; done when the evidence file exists under `build/evidence/asr-zh/results/`.

## 2. Record

- [x] 2.1 Write
      `docs/research/speech-recognition/2026-12-27-synthesized-speech-under-white-noise-on-mlx-audio-0-6-13.md`,
      link it from the two research indexes and the reference page, update the reference page's
      unproved note, the `[mlx-audio]` runtime comment and the CHANGELOG; done when each figure
      names its evidence and its time.
- [x] 2.2 Have the page and script read against their evidence by a reader who has not seen them;
      done when each finding is answered.

## 3. Checks

- [x] 3.1 Run `mise run check` on the change; done when it exits 0.
