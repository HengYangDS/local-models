# Design: quant-chosen capability research

## Context

The 2026-12-26 quant-finance survey maps every model kind to a capability. The six new and
four existing omitted capabilities already keep their candidates under
`docs/research/<capability>/`. The chosen capabilities the survey names still have their
candidate tables only in the scenario page.

## Goals / Non-Goals

**Goals.** Each chosen capability the survey names gets a dated candidate page in its own
research directory; the scenario page links it; the research index lists it; a table shared
between capabilities is split by the capability it serves.

**Non-goals.** Changing any catalog entry or measurement; adding a reference page; moving the
tables that are not a capability (fine-tuning bases, optimisation solvers, benchmarks).

## Decisions

- **Split by capability.** C1 embeddings split into `text-embedding` (text models),
  `multimodal-embedding` (`Qwen3-VL-Embedding-2B/8B`) and `code-retrieval`
  (`blink-code-16M`). D1 general models split into `text-generation` (the LLM rows) and
  `visual-understanding` (the three Qwen-VL rows). D2 finance-tuned LLMs and the I code models
  join `text-generation` and `code-completion` respectively. The streaming row of A2 stays on
  the speech-recognition page with its capability named `streaming-speech-recognition`.
- **The code-model table moves to `code-completion`.** That capability is omitted, not chosen,
  but its rows are a capability table, and leaving them behind would break the rule that the
  scenario page carries no capability table.
- **One new index each for `code-retrieval`, `code-completion` and `visual-understanding`.**
  Those directories had no index file; the others get one line appended.
- **Notes move with their table.** Scenario-level guidance (licence red lines, memory tiers,
  excluded items) stays in the survey.

## Risks / Trade-offs

- The survey's sections become pointers; a reader of the survey alone follows links.
- The rows keep the survey's metadata; no new measurement is made.

## Open Questions

- None.
