## Context

Each chosen-capability page under `docs/reference/capabilities/` states the conclusion, the
measurements on this host, how to run the evaluation, what is unproved and the research it
rests on. Twelve pages have all five sections; three (`image-generation`,
`multimodal-embedding`, `reranking`) have no `Limits and unproved` section, and the only
structural test checks the page set against the catalog.

## Goals / Non-Goals

**Goals:** state the limits of the three pages from their research records, and gate the
section structure of every capability page so a missing section fails the suite.

**Non-Goals:** new measurements; changing the catalog or the conclusions; checking prose
style.

## Decisions

- **The limits come from the research pages already on record.** No new measurement is added:
  the text restates the unproved points of `image-generation.md`, `embeddinggemma-2.md`,
  `embeddinggemma-2-and-jina-omni.md`, `reranking-measured-again.md`,
  `jina-native-reranker-pilots.md` and the reranking conclusion.
- **One section list in the test.** The test names the five level-two headings once and checks
  every capability page against that closed set.

## Risks / Trade-offs

- A future page that legitimately needs another section would fail the test until the list is
  changed; that is the point of the gate.
