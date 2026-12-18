## 1. Judge sidecar

- [x] 1.1 In `judge.py`, guard the model call and `validate` together so any exception or bad
      answer becomes the existing `ambiguous` abstention; done when tests cover bad JSON, an
      unexpected answer shape, an HTTP/protocol error and a timeout, each returning `ambiguous`
      with a reason and exit 0.
- [x] 1.2 In `judge.py`, match the reply form's `## 决定` heading with `FORM_HEADING` and
      remove only that heading, so the word 决定 inside a question is kept; done when a test
      shows "这个决定是谁做的？" arrives whole.
- [x] 1.3 In `ledgers.py`, split JSONL on `"\n"` only; done when a test with U+2028 in a row
      reads one object.
- [x] 1.4 In `judge_items.py`, keep failed calls out of the resume set and retry them on resume;
      done when a test shows a row with "model call failed" is judged again and a row's request
      seconds are recorded.
- [x] 1.5 In `eval_set.py`, return `None` when the transcript lacks the message id and add each
      new candidate to the seen set; done when tests cover both.
- [x] 1.6 In `score.py`, compute p90 as the nearest-rank value; done when a small-sample test
      shows p90 never exceeds the maximum.

## 2. Measurement scripts

- [x] 2.1 Fix `audio_zh_sound.py` reported quantity: playback reads the mix, TTS sample rate is
      kept, tags come from a hash or full name (not 4 chars), speech-only is once per sentence,
      other-class beds exist; done when each parser/metric has a model-free test.
- [x] 2.2 Fix `align_noisy.py`: synthesize its own clean recordings with `align_eval.synth`,
      score a clean condition beside the noise conditions, measure the achieved SNR after
      scaling with the peak-guard factor, and give each language its own seed; done when
      tests cover each.
- [x] 2.3 Fix `asr_zh_numbers.py`: 万一, 一百五, contiguous numeral runs; done when tests cover
      each case.
- [x] 2.4 Fix `align_eval.py` English sentence joining, `align_real.py` resolving clips beside
      the manifest, and `align_real2.py` counting only compared positions; done when tests
      cover each.
- [x] 2.5 Fix `asr_noise.py` measured SNR after scaling; `asr_zh.py` FLEURS header, unknown
      corpus value exits non-zero, incremental row writes; done when tests cover each.
- [x] 2.6 Fix `music_eval.py` units and `ocr_degraded.py` perspective corners; done when tests
      cover both.
- [x] 2.7 Fix `blink_eval.py` relative-path SKIP and word-boundary identifier check;
      `mmembed_eval.py` reports `args.model` and filters by `audio_rows`; `audio_emotion_control.py`
      neutral/calm synonym order; done when tests cover each.
- [x] 2.8 Fix the remaining OCR script findings in groups 1 and 4: an unknown corpus, variant,
      model or shape exits non-zero, and a run whose model calls all failed exits non-zero; done
      when tests show each refusal.

## 3. Failure safety and destructive defaults

- [x] 3.1 Long-run scripts create their output directory at start and append one JSONL row per
      finished item with the summary derived from it (`audio_eval.py`, `asr_noise.py`,
      `asr_zh.py`, `video_eval.py`, `music_eval.py`, `ocr_degraded.py`, ...); done when tests
      show rows survive a failure at the next item in `audio_eval.py`, `asr_noise.py`,
      `video_eval.py` and `ocr_degraded.py`.
- [x] 3.2 `render_cards.py` creates the `--html` parent directory; done when a test writes to a
      nested html path.
- [x] 3.3 `live_replay.py` deletes only a target carrying its marker and copies with `.DS_Store`
      ignored, and `--check` deletes nothing; `reorder_regions.py` runs its dropped-region guard
      on multi-page input and refuses to overwrite its input; done when tests cover each.
- [x] 3.4 `document_ocr/pipeline.py` fails when its server child exits and checks the served
      model id before use; done when pipeline tests cover both.
- [x] 3.5 `review-page.html` escapes every interpolation, ignores keydown inside inputs and
      repeats, averages the two middle timings, and revokes object URLs; done when a test shows
      a script tag cannot be injected.
- [x] 3.6 `video_eval.py` cleans its process group, fixes the watchdog race, and reports the
      actual stop reason; done when tests cover the stop reason and cleanup.
- [x] 3.7 Every command in section 2 and this section refuses unknown, empty or invalid input
      non-zero rather than succeeding empty; done when tests show the refusals.

## 4. Acceptance

- [x] 4.1 `mise run check` passes on the change (formatting, lint, suite, OpenSpec, Prettier).
- [x] 4.2 Re-run each affected measurement whose corrected value can change a published number,
      and record for the others why a focused test suffices; done when the capability and dated
      research pages state the new number, the date and the correction, or the unchanged number.
      Re-run on 2026-12-17, with the 2026-12-17 evidence files named on each capability page:
      music generation (re-scored from saved transcripts), code retrieval, speech recognition
      (`asr zh`, `asr noise`), speech alignment (`synthetic`, `noisy`), audio understanding
      (`tasks`, `sound-zh`, `emotion-control`), document OCR (`degraded`, `glm`). Focused tests
      only, no re-run: `align_real`, `align_real2` (path resolution, count and unquoted p90
      index; the real-speech numbers do not change), `mmembed_eval`, `audio_eval`,
      `embed_hard`, `smoke`, `longctx_probe`, `audio_analysis`, `asr_noise_analysis`,
      `pipeline`, `reorder_regions`, `video_eval`, `instruction_extraction/*`; their fixes
      change validation, exit status, incremental writes, path resolution or an unquoted
      statistic, not a published number.
