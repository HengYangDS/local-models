## 1. Measure

- [x] 1.1 Add `--embed` and `--instruct` to `rerank_eval.py` and report the embedding's own recall; done when the default run keeps producing the same rerank@1 and rerank@5.
- [x] 1.2 Run `local-models eval reranking recall --hard --embed qwen3-embedding:8b` in a host ticket; done when the output is under `build/evidence/reranking/`.
- [x] 1.3 Run the same with `--instruct` and with `--embed qwen3-embedding:0.6b --instruct`; done when both outputs are under `build/evidence/reranking/`.

## 2. Record

- [x] 2.1 Write the results into a research page under `docs/research/capabilities/reranking/`; done when every figure matches the evidence files and the ticket logs.
- [x] 2.2 Update `docs/reference/capabilities/reranking.md` and `CHANGELOG.md`; done when both state what was measured and what remains unproved.
- [x] 2.3 Have the change read by a reader who has not seen it; done when each finding is answered.

## 3. Checks

- [x] 3.1 Run `mise run check`; done when it exits 0.
