---
subject: local-models:research:speech-recognition:2026-12-27-auto-language-on-mlx-audio-0-6-13
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-recognition.md
---

# Automatic language detection on mlx-audio 0.6.13 (2026-12-27)

The date is local time (UTC+8); times below are local unless a line says UTC. The
[2026-12-23 page](2026-12-23-chinese-asr-on-mlx-audio-0-6-13.md) left open the 2026-12-09 check
of 100 sentences with the language left to the model, and the reference page listed it as not
repeated on mlx-audio 0.6.13. This run repeats that check on the same 100 FLEURS clips and
compares the text with the 2026-12-17 `auto_tail` rows and the 0.6.13 Chinese-specified rows.

## How it was run

- **Command.** `local-models eval speech-recognition cer --corpora fleurs --limit 100 --auto`,
  in a host ticket; mlx-audio 0.6.13, the same two models (`Qwen3-ASR-0.6B-bf16` and
  `Qwen3-ASR-1.7B-bf16`) and the same first 100 FLEURS clips as the 2026-12-17 `auto_tail`
  check. With `--auto` the language is left to the model.
- **Ticket.** `build/runtime/work/asr-auto-0613.log`: queued 14:12:36, admitted 14:29:07,
  released 14:29:58 exit 0.
- **Evidence.** `build/evidence/asr-zh/results/asr_zh-20261227-062907-auto.out`,
  `asr_zh-20261227-062907-0.6b.json`, `asr_zh-20261227-062907-1.7b.json` and their `.rows.jsonl`
  files. The 2026-12-17 rows are in `asr_zh-20261217-160445-*`, the 0.6.13 Chinese-specified
  rows in `asr_zh-20261223-105421-*`.

## Result

| Model | CER (auto) | Ref chars | Sub / del / ins | Audio     | Generation | RTF   | Peak memory |
| ----- | ---------- | --------- | --------------- | --------- | ---------- | ----- | ----------- |
| 0.6B  | 7.02%      | 3,502     | 79 / 134 / 33   | 1,104.8 s | 16.8 s     | 0.015 | 2.69 GB     |
| 1.7B  | 6.28%      | 3,502     | 57 / 137 / 26   | 1,104.8 s | 31.8 s     | 0.029 | 5.41 GB     |

- **Same text as 2026-12-17.** For both models the 0.6.13 auto-language text is identical to the
  2026-12-17 `auto_tail` text on 100 of 100 clips; the rates are the same (7.02% and 6.28%).
- **Against specifying Chinese on 0.6.13.** On exact strings the 0.6.13 auto-language text is
  identical to the 0.6.13 Chinese-specified text on 97 of 100 clips for both models; after the
  script's normalisation (punctuation and case stripped) it is 100 of 100 (0.6B) and 99 of 100
  (1.7B), the same as the 2026-12-09 page reports for the 2026-12-17 check. The Chinese-specified
  rates on the first 100 clips were 7.02% (0.6B) and 6.25% (1.7B).
- **Conclusion.** On mlx-audio 0.6.13 leaving the language to the model costs little or nothing
  measurable on these 100 clips (1.7B 6.28% against 6.25%, one character in 3,502; 0.6B equal),
  as on 0.6.12; the earlier conclusion stands.

## Limits and unproved

- One run on the first 100 FLEURS clips (read Wikipedia sentences, no noise); not the full
  1,309 recordings and not AISHELL.
- The other 2026-12-09 checks not repeated on 0.6.13 are the five synthesized sentences under
  white noise and the model-free `onsets` check (a speech-alignment check).
