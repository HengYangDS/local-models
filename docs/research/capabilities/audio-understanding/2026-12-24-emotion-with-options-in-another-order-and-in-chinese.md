---
subject: local-models:research:audio-understanding:2026-12-24-emotion-with-options-in-another-order-and-in-chinese
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/audio-understanding.md
---

# Emotion in the voice: option order and Chinese, on mlx-audio 0.6.13 (2026-12-24)

Two emotion evaluations of Qwen2-Audio were run again on mlx-audio 0.6.13: English emotion with the
options in another order, last run on 2026-12-17, and the Chinese emotion set, last run on 2026-12-10.
**Every answer is the same as in the earlier runs**, so their figures hold on 0.6.13.

## Options in another order, English

48 clips, each asked three ways: with the options in the given order, with the order reversed, and
with an open question. All answers are the same as on 2026-12-17.

| Question         | Accuracy |
| ---------------- | -------- |
| Options in order | 47.9%    |
| Options reversed | 43.8%    |
| Open             | 54.2%    |

Only 13 of the 48 answers are the same with the order reversed. The score therefore says little about
hearing the emotion; it moves with the wording of the options.

## Chinese emotion set

48 clips of CASIA, six emotions and four speakers, asked in Chinese with the options in order, with
them reversed, and open, and asked in English two ways. All answers are the same as on 2026-12-10.

| Question                  | Accuracy |
| ------------------------- | -------- |
| Chinese, options in order | 27.1%    |
| Chinese, options reversed | 33.3%    |
| Chinese, open             | 33.3%    |
| English, options in order | 18.8%    |
| English, open             | 33.3%    |

41 of the 48 Chinese answers are the same with the order reversed.

## How they were run

- `local-models eval audio-understanding emotion-control`, admitted at 10:20:25 and released at
  10:21:26 (UTC+8).
- `local-models eval audio-understanding emotion-zh`, admitted at 10:26:00 and released at 10:27:35.
- Each alone in its host ticket. mlx-audio 0.6.13, mlx 0.32.5, transformers 5.27.0. The model is
  Qwen2-Audio-7B-Instruct-4bit, as on 2026-12-17.

## Evidence

- `build/evidence/audio/emotion_control-022125.out` against `emotion_control-165146.out`, and
  `build/evidence/ocr-audio-20261223/compare_control.out`.
- `build/evidence/audio/emotion_zh-022734.out` against `emotion_zh-134240.out`, and
  `build/evidence/ocr-audio-20261223/compare_zh_emotion.out`. The ticket logs are in
  `build/evidence/audio/tickets-20261223/`.

## Unproved

48 clips of acted readings in each set. Both earlier runs came before later changes to the scripts
(the Chinese set on a release before 0.6.12, the control before 2026-12-18); the answers being the
same shows those changes did not move them.
