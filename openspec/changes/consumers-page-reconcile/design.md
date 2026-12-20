## Context

The catalog spec says documents cite catalog keys for the current state and do not restate a model
choice, a version or a pin; the 2026-12-17 layout design gives this page the projects that may need
a model but run none yet. The 2026-12-20 retrospective kept the disagreement between the page and
`catalog/consumers.toml` open as risk 4, and the 2026-12-17 retrospective's root cause 1 asked for
a test that refuses a model choice in `docs/reference/` that contradicts the catalog; none was
written.

## Goals / Non-Goals

**Goals:** the page and the catalog say the same thing about who runs a model today; the page
names capabilities by catalog key and links their pages instead of restating models and numbers;
stale statements are corrected; a test keeps the pages and the catalog in agreement.

**Non-Goals:** changing `catalog/`; rewriting the capability pages; editing the dated plans and
retrospectives that mention the old count of projects.

## Decisions

- **The declared consumers are read from the catalog, not written into the page's prose.** The
  page has one table of them with the capability keys each uses, and a test compares that table
  with `catalog/consumers.toml`. Whether a repository exists is not a catalog fact: the page lists
  the repositories under `~/projects` that carry an `.ethos/` directory, read on 2026-12-20 (18, of
  which three are declared consumers), and drops `ddwg-essentials-film`, which has no directory.
- **Capability pages keep their status line, and a test checks it against the catalog.** Each
  page opens with "Status in the catalog: ..." naming the status, chosen and alternative models;
  the test parses that line against `catalog/capabilities.toml` and checks that the pages are
  exactly the chosen capabilities.
- **No count of governed projects in the prose.** No list of ETHOS-governed repositories is kept
  in this repository or the notes; the page names the repositories it lists and leaves governance
  to ETHOS, which each repository declares for itself.

## Risks / Trade-offs

- The list of repositories is a reading of `~/projects` on 2026-12-20, not a catalog entry; a new
  repository is added to the page by hand until it is declared in `catalog/consumers.toml`.
