## Context

`semble` 0.9.2 exposes `SembleIndex.from_path(..., model_path=...)`; its default model is
`minishlab/blink-code-16M-int8`. The catalog lists `minishlab/potion-code-16M-v2` as the
alternative for `code-retrieval`, and the reference page says it is not measured. The 12-17
measurements ran on semble 0.9.1 and on two corpora; the `teamai-cli` checkout is no longer on
this host, so the comparison uses this repository only.

## Goals / Non-Goals

**Goals:** one run per model on the same repository and semble version, so the two are
comparable; the script can name the model it measures; the reference page no longer lists
`potion-code-16m` as unmeasured.

**Non-Goals:** changing the chosen model in the catalog; changing semble; a scored evaluation of
other corpora.

## Decisions

- **A `--model` option on `blink_eval.py` rather than a second script.** The gold extraction,
  scoring and evidence format are the same for both models; one flag keeps one code path.
- **Pass the model name to semble; record it in the evidence JSON.** The name is the catalog
  `source` (`hf:minishlab/...`) without the `hf:` prefix; semble resolves it from its cache.
- **Run blink again on 0.9.2 in the same round.** The reference page's numbers are from 0.9.1;
  the comparison is only like-for-like within one version.

## Risks / Trade-offs

- The gold set comes from docstrings that are also indexed; the page repeats that limit.
