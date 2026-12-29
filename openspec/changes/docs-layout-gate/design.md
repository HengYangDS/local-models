## Context

`docs/README.md` names the role homes of the documentation: `decisions/`, `governance/`,
`guides/`, `reference/` and `research/`. DR-0005 makes daily retrospectives, working plans and
superseded snapshots local work records that are not tracked. The test suite reads
`docs/reference/` against the catalog, but nothing checks the rest of the `docs/` tree.

## Goals / Non-Goals

**Goals:** a focused regression that fails when a page is added under `docs/` outside the
declared role homes or without its front matter, so the boundary DR-0005 set is held by
`mise run check`.

**Non-Goals:** moving or renaming any existing page; checking the content of front-matter
values beyond the three declared keys; guarding paths outside `docs/`.

## Decisions

- **One closed set of top-level entries.** The test compares the entries of `docs/` with
  `README.md` plus the five role homes, rather than refusing individual retired names, which
  belong only in history.
- **Front matter must declare `subject`, `role` and `state`.** Every current page does, and
  the keys are the ones the documentation already uses.

## Risks / Trade-offs

- A new role home needs the test's set updated in the same change that adds the directory.
