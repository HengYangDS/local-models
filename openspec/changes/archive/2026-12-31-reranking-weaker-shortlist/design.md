## Context

The 2026-12-23 reranking run reranked the shortlist of `qwen3-embedding:0.6b` with the bare
question. The 2026-12-12 embedding run showed `qwen3-embedding:8b` left fewer right answers in
the top five than the 0.6b model, and reranking after that shortlist was not measured.

## Goals / Non-Goals

**Goals:** measure reranking over the top-20 shortlists of `qwen3-embedding:8b` and of the
0.6b model with the instruction, in the same run as the embedding's own recall.

**Non-Goals:** `multilingual-e5-small` (not served by Ollama on this host); other rerankers;
the clean set.

## Decisions

- **Two options on the existing script.** `--embed` selects the Ollama embedding model, default
  unchanged; `--instruct` writes the task instruction into the query as the 2026-12-12
  embedding run did. The script also reports the embedding's own recall@1 and recall@5 from
  the same shortlist, so before and after come from one run.
- **No change to the default run.** Without the new flags a `--hard` run also prints the
  embedding's own `embed@1` and `embed@5` beside `rerank@1` and `rerank@5`; a clean run's
  output is unchanged.

## Risks / Trade-offs

None material: an option and a measurement.
