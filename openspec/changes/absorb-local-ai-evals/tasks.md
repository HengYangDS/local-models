## 1. Fixtures

- [x] 1.1 Copy `fixtures/asr/{jfk.wav,reference.json,LICENSE}` and `fixtures/tts/reference.json`
      from `~/projects/local-ai-evals/fixtures/` unchanged; done when each copy's SHA-256 equals
      its source file's.
- [x] 1.2 Extend `tests/core/test_fixtures.py` to load `asr/reference` and `tts/reference` and to
      recompute the digest of each file a fixture JSON names, failing on a mismatch; done when
      `mise run check` passes and a changed digest is reported by the test.

## 2. Evidence

- [x] 2.1 Copy `~/projects/local-ai-evals/build/evidence` to `build/evidence/local-ai-evals/`;
      done when file count, total bytes and the sorted per-file digest list equal the source's.

## 3. Research, reference and governance

- [x] 3.1 Write the dated research pages under `docs/research/<capability>/`: speech-recognition
      (Qwen3-ASR original and Nemotron original), speech-synthesis (Qwen3-TTS original),
      reranking (jina-reranker-v3.5 native), document-ocr (GLM-OCR original),
      text-classification (Laya typed decisions), music-generation (ACE-Step source and XL
      Turbo), computer-use (Fara first action), image-generation (Qwen-Image candidate),
      video-generation (LTX original candidate), audio-understanding (Gemma audio candidate),
      text-embedding, multimodal-embedding and text-generation (candidates and pilots); done when
      every cited `build/evidence/local-ai-evals/<run-id>` exists and `mise run check` passes.
- [x] 3.2 Add each new page to its reference page's `informed_by` and `## Research` list and to
      `docs/research/README.md`; `computer-use` has no reference page, so its page is linked
      from `docs/research/README.md` and the capabilities index only; done when each new page
      is linked from every applicable place.
- [x] 3.3 Add the three absorbed rules to `docs/governance/evidence.md`: a fixture pass is not a
      qualification; the parent recomputes the score from the raw output; every run binds the
      inputs it rests on; done when each rule names a measured example from the absorbed record.

## 4. Catalog

- [x] 4.1 In `catalog/models.toml`, add `qwen3-asr-1-7b-original` and complete the revisions of
      `nemotron-asr-streaming-0-6b`, `fara-1-5-4b`, `laya-typed-decisions` and
      `laya-multilingual`; done when the catalog loads and `mise run check` passes.

## 5. Weights and paths

- [x] 5.1 Move `build/evidence/video/weights` to `build/runtime/models/video` and
      `build/evidence/music/weights` to `build/runtime/models/music`; done when each moved tree
      holds the same file list and digests as before the move and the old paths are absent.
- [x] 5.2 Rewrite the path prefix in `catalog/weights/acestep-1.5.tsv`,
      `gemma-3-12b-it-4bit.tsv`, `ltx-2.3-mlx-q8.tsv` and `ltx-2.5-mlx-q8.tsv`; done when
      `local-models verify <package>` passes for all four (the 2026-12-17 log under
      `build/evidence/weights/` records the six passes).
- [x] 5.3 Add `MODELS` and `models()` to `src/local_models/core/paths.py`, use them in
      `video_eval.py` and `music_eval.py`, and update `docs/guides/weights.md`; done when a search
      for `evidence/video/weights` and `evidence/music/weights` in the repository finds nothing
      and `mise run check` passes.

## 6. Environments

- [x] 6.1 Rebuild the ltx-2-mlx environment at `build/evidence/video/ltx-2-mlx` from its locked
      dependencies; done when `local-models doctor` no longer reports `runtimes.ltx-2-mlx` and the
      installed `ltx-2-mlx` entry point starts.
- [x] 6.2 Rebuild the ACE-Step environment at `build/evidence/music/ACE-Step-1.5` from its locked
      dependencies; done when its console script runs from the rebuilt interpreter and
      `local-models doctor` reports no difference for `runtimes.ace-step`.

## 7. Checks and review

- [x] 7.1 Record the Change in `CHANGELOG.md` and run `mise run check`; done when every check
      passes.
- [ ] 7.2 Review the Change independently and read-only, and answer each finding in code or in
      `design.md`; done when no finding is open.
