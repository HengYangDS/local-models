---
subject: local-models:research:speech-recognition:2026-12-23-chinese-asr-under-noise-on-mlx-audio-0-6-13
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/speech-recognition.md
---

# Chinese speech recognition under noise on mlx-audio 0.6.13 (2026-12-23)

Recognition under noise was run again after mlx-audio was upgraded from 0.6.12 to 0.6.13. **Both models
wrote the same text for every one of 1,700 files**, so the figures of 2026-12-17 hold on 0.6.13.

The files are 100 sentences of FLEURS, clean and mixed with four kinds of noise at four levels. The
run makes its mixes again from fixed seeds. All 1,700 files are the same byte for byte as those found
before the run, which the run of 2026-12-17 had left.

Character error rate, the same in both runs:

| Noise         | Model | 20 dB | 10 dB  | 5 dB   | 0 dB    |
| ------------- | ----- | ----- | ------ | ------ | ------- |
| White noise   | 1.7B  | 8.45% | 8.28%  | 9.05%  | 12.42%  |
| White noise   | 0.6B  | 8.28% | 8.82%  | 9.97%  | 15.42%  |
| Street sounds | 1.7B  | 7.48% | 7.37%  | 8.25%  | 11.28%  |
| Street sounds | 0.6B  | 7.40% | 7.57%  | 8.40%  | 12.79%  |
| Canteen crowd | 1.7B  | 8.20% | 8.31%  | 8.94%  | 12.22%  |
| Canteen crowd | 0.6B  | 7.85% | 8.14%  | 9.39%  | 13.11%  |
| Babble        | 1.7B  | 7.94% | 8.37%  | 13.25% | 116.19% |
| Babble        | 0.6B  | 8.11% | 13.08% | 37.92% | 133.32% |

The clean sentences give 6.20% with the 1.7B and 7.02% with the 0.6B. The kinds of noise are those of the
[first page](2026-12-09-chinese-asr.md): street sounds are three recordings of single sounds laid over each
other, the crowd is one recording of a canteen, and the babble is made here from four voices as a
counter-example. A rate above 100% means more errors than the reference has characters. At 0 dB the
babble is as loud as the sentence, and the models write down the wrong voices.

## How it was run

`local-models eval speech-recognition noise`, alone in its host ticket, admitted at 23:44:20 on 12-23 and
released at 00:02:58 on 12-24 (UTC+8). mlx-audio 0.6.13, mlx 0.32.5, transformers 5.27.0. The models are
those of the [run on clean speech](2026-12-23-chinese-asr-on-mlx-audio-0-6-13.md).

## Evidence

- `build/evidence/asr-zh/results/asr_noise-20261223-154421.out` against
  `asr_noise-20261217-161803.out`; the ticket is in `build/evidence/asr-zh/tickets-20261223/`.
- `build/evidence/speech-20261223/compare_noise.out`, written by `compare_noise.py` beside it, and
  `noise-mixes.out` for the files.

## Unproved

The pass that leaves the language to the model was not run again. The noise is mixed into read
sentences by level, without the echo of a room.
