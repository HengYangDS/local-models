## 1. Add the option

- [x] 1.1 Add `--reranker {jina,mmarco}` to `rerank_eval.py`, snapshots from the catalog, mmarco through transformers; done when the default run is unchanged in code and mmarco ranks the same candidates.
- [x] 1.2 Add tests for the default, an unknown name, the score order and a missing snapshot; done when they pass.

## 2. Record and check

- [ ] 2.1 Add the `CHANGELOG.md` entry; done when it sits under `[Unreleased]`.
- [ ] 2.2 Have the change read by a reader who has not seen it; done when each finding is answered.
- [x] 2.3 Run `mise run check`; done when it exits 0.
