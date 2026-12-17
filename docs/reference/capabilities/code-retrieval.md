---
subject: local-models:reference:capability:code-retrieval
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/workstation/2026-12-12-coverage-snapshot.md
---

# Code retrieval

Find the code that matches a description or a symbol. Status in the catalog: `chosen`; chosen `blink-code-16m`; alternatives `potion-code-16m`. The catalog entry is `[code-retrieval]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

semble's built-in `blink-code-16m` with BM25 is what the coding agents use through semble's
MCP server. Its default holds for symbol queries; for queries that describe behaviour,
turning its reranking off is better (hit@1 0.829 against 0.571 on this repository). Chinese
queries return nothing useful, since BM25 splits only ASCII identifiers: use `rg` for them.

## Measured on this host

One run each on two corpora: this repository (486 chunks) and teamai-cli (37,311
TypeScript chunks). Indexing 0.2 to 6 s, 1 to 4 ms per query, CPU only. Evidence:
`build/evidence/blink-*.out`.

## Run it

`local-models eval code-retrieval blink` (light; `--root` changes the corpus).

## Limits and unproved

The questions come from the first paragraph of each docstring, the same text that is
indexed, which may overstate the scores. The MCP tool does not expose the reranking switch.
`potion-code-16m` is not measured. The measurements used semble 0.7.4; the catalog now declares
0.9.1, which was not measured.

## Research

- [2026-12-12-coverage-snapshot](../../research/workstation/2026-12-12-coverage-snapshot.md)
