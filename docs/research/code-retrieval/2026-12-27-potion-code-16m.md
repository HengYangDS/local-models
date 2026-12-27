---
subject: local-models:research:code-retrieval:2026-12-27-potion-code-16m
role: research
state: canonical
relations:
  informs: ../../reference/capabilities/code-retrieval.md
---

# potion-code-16m against blink-code-16m on this repository (2026-12-27)

The date is local time (UTC+8); times below are UTC unless a line says local. The code-retrieval
reference page listed the catalog alternative `potion-code-16m` as not measured; the 2026-12-17
measurements covered only the chosen `blink-code-16m`, on semble 0.9.1. On 2026-12-27 both
models were measured in one round on this repository with semble 0.9.2, through
`local-models eval code-retrieval blink --model <name>`.

## Run

- **Corpus.** This repository in the change's worktree
  `/Users/yheng/projects/local-models-worktrees/20261227-measure-potion-code-16m`: 936 code
  chunks; 120 description queries (the first paragraph of each docstring), 100 symbol queries
  and 9 resolved Chinese probes. The `teamai-cli` checkout the 12-17 run also used is no longer
  on this host, so this round covers this repository only.
- **Runtime.** semble 0.9.2 (`catalog/runtimes.toml` `[semble]`), CPU only, no host ticket.
- **Commands.**
  `local-models eval code-retrieval blink --model minishlab/blink-code-16M-int8 --tag blink` and
  `local-models eval code-retrieval blink --model minishlab/potion-code-16M-v2 --tag potion-code-16m`,
  from the worktree with `PYTHONPATH` set to its `src/`.
- **Evidence.** `build/evidence/blink-045135.out` (04:51:35 UTC, indexing 0.5 s) and
  `build/evidence/potion-code-16m-045139.out` (04:51:39 UTC, indexing 1.1 s), both under the
  worktree and ignored by Git; each file records the model it measured.

## Result

hit@1 / hit@5 / MRR@10 for each setting; the same BM25-only row is identical for both models
because BM25 does not use the embedding.

| Setting           | Model  | Description hit@1 / hit@5 / MRR | Symbols hit@1 / hit@5 / MRR | Chinese hit@1 |
| ----------------- | ------ | ------------------------------- | --------------------------- | ------------- |
| hybrid (auto)     | blink  | 0.400 / 0.592 / 0.491           | 0.670 / 0.720 / 0.689       | 0.0           |
| hybrid (auto)     | potion | 0.400 / 0.575 / 0.491           | 0.680 / 0.720 / 0.697       | 0.0           |
| BM25 only         | both   | 0.367 / 0.650 / 0.496           | 0.660 / 0.760 / 0.695       | 0.0           |
| semantic only     | blink  | 0.342 / 0.725 / 0.499           | 0.540 / 0.600 / 0.571       | 0.0           |
| semantic only     | potion | 0.292 / 0.692 / 0.466           | 0.550 / 0.640 / 0.588       | 0.0           |
| hybrid, no rerank | blink  | 0.742 / 0.858 / 0.786           | 0.190 / 0.570 / 0.348       | 0.0           |
| hybrid, no rerank | potion | 0.683 / 0.850 / 0.755           | 0.190 / 0.570 / 0.357       | 0.0           |

- **Default (hybrid auto).** The two models tie on description hit@1 (0.400) and differ by
  0.01 on symbol hit@1 (blink 0.670, potion 0.680). Neither answers the Chinese probes.
- **Behaviour search with reranking off.** blink is ahead: description hit@1 0.742 against
  0.683, MRR 0.786 against 0.755; the symbol row is the same hit@1 (0.190).
- **Semantic half alone.** blink is ahead on description hit@1 (0.342 against 0.292); potion is
  ahead on symbol hit@1 (0.550 against 0.540).
- **Median query time** 0.4 to 3.0 ms for both; potion indexed in 1.1 s against blink's 0.5 s.
- **Conclusion.** On this repository the two are close and blink is not behind on the setting
  the reference recommends for behaviour search (reranking off); the catalog's chosen model
  remains `blink-code-16m`.

## Limits and unproved

- One run per model on one corpus (this repository, 936 chunks); no `teamai-cli` run, since its
  checkout is no longer on this host.
- The 2026-12-17 numbers in the reference page were taken on semble 0.9.1 and a 908-chunk
  worktree; this round's blink numbers on 0.9.2 are not a re-measurement of that exact setup
  (936 chunks here), so compare models within this page, not against the 12-17 figures.
- The questions come from the first paragraph of each docstring, the same text that is indexed,
  which may overstate the scores; the MCP tool does not expose the reranking switch.
