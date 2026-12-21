## 1. Presentation module

- [x] 1.1 Add `src/local_models/core/screen.py` with `event`, `info`, `warn`, `error` and `debug`,
      and `tests/core/test_screen.py`; done when the tests show one JSON object per line on a
      non-terminal stderr, the human line with `LOG_FORMAT=human`, `LOG_LEVEL=debug` enabling debug
      records, and standard output left empty.
- [x] 1.2 Name `local_models.core.screen` in `tests/capabilities/test_declarations.py` (both
      allowlists and the Python 3.11 files) and in `AGENTS.md`; done when the declaration test passes.

## 2. Migrate the flagged scripts and modules

- [x] 2.1 Migrate the text-generation scripts (`answer_score`, `llama_longctx`, `llama_reasoning`,
      `llama_smoke`, `longctx_probe`, `smoke`) to `screen`; done when none prints and the tests pass.
- [x] 2.2 Migrate the instruction-extraction modules (`eval_set`, `judge_items`, `live_replay`,
      `project_items`, `proposals`, `render_cards`, `score`, `symphron_samples`) to `screen`, and make
      `judge.py` write its answer and dry-run as a Screen Surface document; done when `judge.py` has
      no compact JSON on standard output and the judge-sidecar delta matches its behaviour.
- [x] 2.3 Migrate the speech-recognition scripts (`asr_noise`, `asr_noise_analysis`, `asr_zh`,
      `asr_zh_analysis`, `asr_zh_numbers`) to `screen`; done when none prints and the tests pass.
- [x] 2.4 Migrate the speech-alignment scripts (`align_chunked`, `align_eval`, `align_noisy`,
      `align_onsets`, `align_real`, `align_real2`) to `screen`; done when none prints.
- [x] 2.5 Migrate the audio-understanding scripts (`audio_analysis`, `audio_emotion_control`,
      `audio_emotion_zh`, `audio_understanding`, `audio_zh_sound`) to `screen`; done when none prints.
- [x] 2.6 Migrate the document-OCR files (`pipeline`, `ocr_degraded`, `ocr_glm`, `reorder_regions`)
      to `screen`; done when none prints and the tests pass.
- [x] 2.7 Migrate the remaining scripts (`blink_eval`, `imggen`, `mmembed_eval`, `music_eval`,
      `rerank_eval`, `audio_eval`, `laya_zh_eval_desc`, `laya_zh_urgent3`, `qwen4_intent`,
      `qwen4_urgent3`, `embed_hard`, `video_eval`) to `screen`; done when none prints and the tests
      pass.

## 3. Tests and checks

- [x] 3.1 Update the capability tests that read script output to read the log records on standard
      error; done when the suite passes.
- [x] 3.2 Run the ETHOS screen scan on the lane and `mise run check`; done when the scan reports
      only `judge.py` and the check exits 0.
- [ ] 3.3 Have the change read by an independent reader; done when every finding is answered.
