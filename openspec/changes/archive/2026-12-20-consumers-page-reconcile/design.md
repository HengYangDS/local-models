## Context

The catalog spec says documents cite catalog keys for the current state and do not restate a model
choice, a version or a pin; the 2026-12-17 layout design gives this page the projects that may need
a model but run none yet. The 2026-12-20 retrospective kept the disagreement between the page and
`catalog/consumers.toml` open as risk 4.

## Goals / Non-Goals

**Goals:** the page and the catalog say the same thing about who runs a model today; the page
names capabilities by catalog key and links their pages instead of restating models and numbers;
stale statements are corrected; a test keeps the consumers table and the page's capability keys in
agreement with the catalog.

**Non-Goals:** changing `catalog/`; rewriting the capability pages; editing the dated plans and
retrospectives that mention the old count of projects.

## Decisions

- **The declared consumers are read from the catalog, not written into the page's prose.** The
  page has one table of them with the capability keys each uses, and a test compares that table
  with `catalog/consumers.toml` and checks every capability key the page names is declared. Whether
  a repository exists is not a catalog fact: the page lists the canonical repositories under
  `~/projects` that carry an `.ethos/` directory, read on 2026-12-20 (18, the `-candidate-dev`
  worktrees set aside; three are declared consumers), and drops `ddwg-essentials-film`, which has
  no directory.
- **The capability pages are checked by presence, not by their status line.** The set of pages
  under `docs/reference/capabilities/` equals the capabilities the catalog marks `chosen`. Each
  page's "Status in the catalog" line also names the chosen and alternative model keys; a test
  that required those names to match the catalog would make a chosen-model change edit sixteen
  pages, against the spec's scenario that no document needs an edit. This Change does not lock
  those lines in; reading model keys out of the capability pages is left to its own Change.
- **No count of governed projects in the prose.** No list of ETHOS-governed repositories is kept
  in this repository or the notes; the page names the repositories it lists and leaves governance
  to ETHOS, which each repository declares for itself.

## Risks / Trade-offs

- The list of repositories is a reading of `~/projects` on 2026-12-20, not a catalog entry; a new
  repository is added to the page by hand until it is declared in `catalog/consumers.toml`.
- The capability pages still restate the chosen and alternative model keys in their status lines,
  which the catalog spec's "no document needs an edit" scenario treats as a restatement. The spec
  is left as it is and the gap is recorded here for a later Change.
