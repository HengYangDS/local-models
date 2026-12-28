---
subject: local-models:research:speech-recognition:original-asr-pilots
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-recognition.md
---

# Original ASR checkpoints: Qwen3-ASR-1.7B and Nemotron-3.5-ASR pilots (2026-10-12)

This page records two bilingual pilots of original ASR checkpoints, run on 2026-10-12 through
unchanged installed runtimes and scored against thresholds declared before the run. Each model
also has a shortlist record here: its repository, revision, licence and the runtime it ran in.
Both pilots failed on Mandarin and admitted no default. They were run in
the earlier local evaluation repository while it was a separate repository; the record moved here on
2026-12-17 and its evidence now sits under `build/evidence/local-ai-evals/`.

## Qwen3-ASR-1.7B original (`qwen3-asr-1-7b-original`)

Shortlist record: `Qwen/Qwen3-ASR-1.7B`, revision `7278e1e70fe206f11671096ffdd38061171dd6e5`,
Apache-2.0, original BF16 weights. All eleven original files were checked against their source
identities, and the unchanged `mlx-audio` 0.5.8 strict loader loaded the original checkpoint
directly. This checkpoint replaced an earlier HF-variant binding in the shortlist.

The preregistered FLEURS pilot used four English and four Mandarin utterances, clean and
noisy: sixteen serial calls in all (fifteen new native calls and one offline replay of an
earlier completed transcript). The parent recomputed word and character error from the
returned text.

| Condition | English micro WER | Mandarin micro CER | Against the declared threshold  |
| --------- | ----------------- | ------------------ | ------------------------------- |
| Clean     | 7/76 (9.21%)      | 37/188 (19.68%)    | English passed; Mandarin failed |
| Noisy     | 4/76 (5.26%)      | 39/188 (20.74%)    | English passed; Mandarin failed |

`cmn_hans_cn-1779-clean` also exceeded the per-clean ceiling with 40% against 30%. The
largest new child footprint observed was about 5.37 GiB, below the declared 12 GiB envelope;
sampled counters are lower-bound observations, not a whole-pipeline peak. The pilot is
rejected; it is not an ASR default or a general model ranking.

Evidence: `build/evidence/local-ai-evals/20261012T0733-asr-origin-decision/` (source and
decision), `build/evidence/local-ai-evals/20261012T0820-qwen-bilingual-asr-resume/` (completed
pilot), `build/evidence/local-ai-evals/20261012T0811-qwen-original-bilingual-asr/` (failed
receipt).

## Nemotron-3.5-ASR streaming original (`nemotron-asr-streaming-0-6b`)

Shortlist record: original NeMo archive `nvidia/nemotron-3.5-asr-streaming-0.6b`, revision
`ea30d66debe3740a08b573244286791d423d6b3e`, 2,368,284,501 bytes, SHA-256
`210214ed94039bf6bfbb9a047c7fa289628db75b103e2bf6381fa78285436a74`, licence OpenMDW-1.1. The
projection kept 167 config fields, 121 prompt aliases and a 13,087-entry vocabulary, and
mapped 657 original F32 tensors to 653 native parameters (two preprocessing buffers excluded,
two recurrent bias pairs combined). The projected arrays, saved readbacks and strict-loaded
parameters matched bitwise; that proves the projection, not forward numerical equivalence.

The pilot used four English and four Mandarin FLEURS utterances, clean and noisy, in sixteen
serial native calls. The error ceilings were 10% for clean and 20% for noisy input, per
language.

| Condition | English micro WER | Mandarin micro CER | Against the declared threshold |
| --------- | ----------------- | ------------------ | ------------------------------ |
| Clean     | 7/76 (9.21%)      | 71/188 (37.77%)    | Mandarin failed                |
| Noisy     | 13/76 (17.11%)    | 74/188 (39.36%)    | Mandarin failed                |

`en_us-1669-clean` exceeded the 30% individual ceiling. The bilingual pilot is rejected. The
observed native process maxima were about 2.85 GiB for the conversion, 5.19 GiB for strict
loading, 2.99 GiB for the corpus and 3.01 GiB for streaming; whole-pipeline peaks are unproved.

A separate 11-second JFK protocol fixture (`fixtures/asr/jfk.wav`) ran once offline and once
as a streaming session fed 100 ms of PCM at a time, then closed and flushed. The 111 recorded
events gave equal final whitespace-normalized text. Feeding was not clock-paced; this is one
scripted differential, not realtime latency or streaming reliability.

Two other Nemotron paths stayed held: the original config read returned native defaults rather
than semantic parity, and the third-party conversion
(`mlx-community/nemotron-3.5-asr-streaming-0.6b`, revision
`e550040c0478027ed679b2b6b0d055502c103663`) has a licence mismatch between its canonical and
conversion cards and names no exact base revision. Five derived runtime files totalling
2,552,750,221 bytes were retired after the pilot.

Evidence: `build/evidence/local-ai-evals/20261012T1448-nemotron-original-archive/`,
`build/evidence/local-ai-evals/20261012T1510-nemotron-native-conversion/`,
`build/evidence/local-ai-evals/20261012T1512-nemotron-bilingual-corpus/`,
`build/evidence/local-ai-evals/20261012T1519-nemotron-streaming-protocol/`,
`build/evidence/local-ai-evals/20261012T1542-nemotron-source-disposition/`.

## What this does not show

Both pilots are small frozen FLEURS subsets scored against declared thresholds; neither ranks
the model in general. The written-reference versus spoken-parenthetical uncertainty in the
FLEURS transcripts was never resolved by changing a score. The runtime environment was the
`mlx-vlm` 0.7.6 uv-tool environment with `mlx-audio` 0.5.8 on Python 3.12.15, not the
`mlx-audio` 0.6.12 the host declares today. The chosen model for this capability, measured on
this host on 2026-12-09, is described on the [reference page](../../../reference/capabilities/speech-recognition.md).
