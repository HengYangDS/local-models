## Context

The owner asked for a reference for one RTX 6000 Pro (96 GB) covering quant-finance scenarios,
open-weight models only, three memory tiers and no Mac. An HTML page was produced in
`build/artifacts/` (ignored by Git) from the 2026-12-18 survey and a licence check of
2026-12-25. The owner found the research incomplete: quant-finance model kinds were not in
`docs/research/`.

## Goals / Non-Goals

**Goals:** one dated research page under `docs/research/` that lists the quant-finance model
kinds, the open-weight candidate in each kind, its licence, parameter count and tier, and a
clear statement of what was not verified or measured.

**Non-Goals:** downloading or measuring any model; changing a catalog entry; keeping the HTML
artifact in Git.

## Decisions

- **A new `docs/research/quant-finance/` group.** The page is not a capability record; a
  scenario group keeps it findable without stretching the capability list.
- **Metadata, not measurements.** Licences and parameter counts are the Hugging Face and GitHub
  API values read on 2026-12-25 and 2026-12-26; memory tiers are estimates from parameter
  counts. Host figures are quoted from the capability reference pages only.
- **Finance-specific kinds and the tools beside them.** The scenario map is the index every
  section fills: data production, text signals, retrieval, research and generation, prediction,
  decision and optimisation, factors and causality, development support, compliance, evaluation.

## Risks / Trade-offs

- A model outside the queries is not covered.
- Custom (`other`) and undeclared licences need the card read before any external use; the page
  marks them.
