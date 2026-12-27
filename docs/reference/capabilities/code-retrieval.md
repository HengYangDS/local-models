---
subject: local-models:reference:capability:code-retrieval
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/workstation/2026-12-12-coverage-snapshot.md
    - ../../research/code-retrieval/2026-12-27-potion-code-16m.md
---

# Code retrieval

Find the code that matches a description or a symbol. Status in the catalog: `chosen`; chosen `blink-code-16m`; alternatives `potion-code-16m`. The catalog entry is `[code-retrieval]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

semble's built-in `blink-code-16m` with BM25 is what the coding agents use through semble's
MCP server. Its default holds for symbol queries (hit@1 0.642 on this repository, 0.842 on
teamai-cli); for queries that describe behaviour, turning its reranking off is better (hit@1
0.783 against 0.383 on this repository and 0.525 against 0.325 on teamai-cli). Chinese
queries return nothing useful, since BM25 splits only ASCII identifiers: use `rg` for them.

## Measured on this host

One run each on two corpora on 2026-12-17 with semble 0.9.1: this repository (908 chunks in
the change's worktree, 95 symbol queries and 120 description queries) and teamai-cli (37,311
TypeScript chunks, 120 symbol queries and 120 description queries). Indexing 0.3 s and 4.0 s;
median query time 0.2 to 2.4 ms and 1.0 to 7.5 ms; CPU only. Re-measured after the
`blink_eval.py` fixes: a name that appears inside a call in a docstring no longer enters the gold
set, and a symbol query counts only names defined once in the corpus. The 2026-12-12 run on 486
chunks gave hit@1 0.571 for the default and 0.829 without reranking on 70 description queries.
Evidence: `build/evidence/blink-155644.out` and `blink-teamai-cli-155654.out`; the same run on
the main checkout (783 chunks) is `blink-155530.out`.

On 2026-12-27, with semble 0.9.2 and `--model` on `blink_eval.py`, `blink-code-16m` and the
alternative `potion-code-16m` were measured in one round on this repository (936 chunks, 120
description and 100 symbol queries): at the default hybrid the two tie on description hit@1
(0.400) and differ by 0.01 on symbols (0.670 against 0.680); with reranking off blink is ahead
(0.742 against 0.683, MRR 0.786 against 0.755). The catalog's chosen model remains
`blink-code-16m`. Evidence:
`build/evidence/blink-045135.out` and `build/evidence/potion-code-16m-045139.out` in the
`20261227-measure-potion-code-16m` worktree.

## Run it

`local-models eval code-retrieval blink` (light; `--root` changes the corpus).

## Limits and unproved

The questions come from the first paragraph of each docstring, the same text that is
indexed, which may overstate the scores. The MCP tool does not expose the reranking switch.
`potion-code-16m` is measured on this repository only (2026-12-27, semble 0.9.2), not on
teamai-cli. The 2026-12-17 measurements ran on semble 0.9.1; the 2026-12-12 measurements used
0.7.4.

## Research

- [2026-12-12-coverage-snapshot](../../research/workstation/2026-12-12-coverage-snapshot.md)
- [2026-12-27-potion-code-16m](../../research/code-retrieval/2026-12-27-potion-code-16m.md)
