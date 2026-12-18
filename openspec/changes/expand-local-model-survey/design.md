# Design

## Context

See proposal.md - Why. This change records a survey and widens the catalog's list of omitted
scenarios; it changes no executable behavior and no model choice.

## Goals / Non-Goals

- Goal: one dated page a reader can use to decide, for any scenario, what a 96 GB device can run
  now and what moves to a single CUDA GPU; and a catalog that lists every scenario surveyed,
  including those deliberately without a model.
- Non-goal: choosing or downloading a new model, running new measurements, adding models to
  `catalog/models.toml` (it lists only models measured here or depended on), or changing
  evaluations.

## Decisions

- **Where the survey lives.** One dated page under `docs/research/workstation/`. Research pages
  report what was known on their date and are not updated; the reference capability pages keep
  the current conclusions and change only when a choice changes. No choice changes here.
- **Evidence labels.** Every row is marked as measured on this host (citing the existing
  reference or research page) or as a public figure (not run here). Candidate models stay out of
  the catalog until one is installed and measured.
- **Memory arithmetic.** Device memory is estimated from the published parameter count and the
  quantisation width, plus a small overhead for embeddings and buffers, plus the KV cache for the
  context; MoE models are sized by total parameters because all experts must be resident, and
  ranked by active parameters for speed. Tiers are the old 32 GB line, 32 to 64 GB, and 64 to
  96 GB. No estimate is reported as a measurement.
- **Scenario list.** The survey's scenario map is the union of the catalog's capabilities and
  the jobs the survey found without one. A job found without a model needs a catalog entry so
  the catalog stays the single declared list; an entry whose job has no consumer is `omitted`
  with a reason that points at the survey page for its candidates.
- **Migration axis.** Each scenario states the runtime used on this host (MLX, Ollama, or the
  model's own tool) and the runtime to use on a CUDA single GPU, and which artefacts are
  portable (GGUF, safetensors) and which are Mac-only conversions (MLX-quantised bundles).

## Risks / Trade-offs

- [Public figures change and were not checked against the model owner's page on the survey date]
  -> the page marks them public and says a measurement on this host decides a choice.
- [A reader takes the survey as a measurement] -> the page states what was run here and that
  the only measured numbers are the ones already on the reference pages.
- [An omitted entry is read as a permanent decision] -> each reason says the candidates are in
  the survey page and that a real consumer reopens it.

## Migration Plan

Documentation and catalog only; revert the commit to undo. No runtime state is touched.
