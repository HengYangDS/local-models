## 1. Rewrite

- [x] 1.1 Document OCR: state the refusals and the dry run as exact directory listings, the
      printed order as exact text and `server_ready` as `is False` in
      `tests/capabilities/document_ocr/test_pipeline.py`,
      `tests/capabilities/document_ocr/test_ocr_degraded.py` and
      `tests/capabilities/document_ocr/test_reorder_regions.py`; done when they pass.
- [x] 1.2 Audio and speech: an empty load list, an exact clip tag, an exact saved row, and the
      `CASES` equality alone in
      `tests/capabilities/audio_understanding/test_audio_understanding.py`,
      `tests/capabilities/audio_understanding/test_audio_zh_sound.py`,
      `tests/capabilities/speech_recognition/test_asr_noise.py` and
      `tests/capabilities/speech_alignment/test_align_noisy.py`; done when they pass.
- [x] 1.3 Video, text and embeddings: an exact directory listing after a failed clip, `is False`
      for a stopped process, the exact command without a projector, exact rubric results and the
      exact key set of the scored event in
      `tests/capabilities/video_generation/test_video_eval.py`,
      `tests/capabilities/text_generation/test_llama_smoke.py`,
      `tests/capabilities/text_generation/test_deeper_measurements.py` and
      `tests/capabilities/multimodal_embedding/test_mmembed_eval.py`; done when they pass.
- [x] 1.4 Instruction extraction: the exact scratch configuration and records listing, an
      allow-list of unescaped template expressions, the parsed card data, an exact directory
      listing, the exact judge output keys and the exact memory-check tuple in
      `tests/capabilities/instruction_extraction/test_live_replay.py`,
      `tests/capabilities/instruction_extraction/test_review_page.py`,
      `tests/capabilities/instruction_extraction/test_ledgers.py`,
      `tests/capabilities/instruction_extraction/test_scoring.py` and
      `tests/capabilities/instruction_extraction/test_judge.py`; done when they pass.
- [x] 1.5 Core: the exact runtime findings and `is False` for a missing ticket in
      `tests/core/test_doctor.py` and `tests/core/test_evaluations.py`, with the repeated
      one-consumer check removed; done when they pass.

## 2. Checks

- [x] 2.1 Scan the suite for `not in`, `assert not`, `not any`, `not all`, `!=` and
      `not ....exists()` in assertions; done when it finds none.
- [x] 2.2 Run `mise run check` on the change; done when it exits 0.
