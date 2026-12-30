## 1. Record

- [x] 1.1 Add a `Limits and unproved` section to the `image-generation` page from its research page; done when every clause matches `docs/research/capabilities/image-generation/image-generation.md`.
- [x] 1.2 Add the same section to `multimodal-embedding` from `embeddinggemma-2.md` and `embeddinggemma-2-and-jina-omni.md`; done when every clause matches those pages.
- [x] 1.3 Add the same section to `reranking` from `reranking-measured-again.md` and `jina-native-reranker-pilots.md`; done when every clause matches those pages.
- [x] 1.4 Add a test in `tests/core/test_reference_pages.py` that each capability page declares the five level-two headings in order; done when a page with a missing, extra or reordered heading fails it.
- [x] 1.5 Add the `CHANGELOG.md` entry; done when it sits under `[Unreleased]` / `### Added`.
- [x] 1.6 Have the change read against the research pages by a reader who has not seen it; done when each finding is answered.

## 2. Checks

- [x] 2.1 Run `mise run check`; done when it exits 0.
