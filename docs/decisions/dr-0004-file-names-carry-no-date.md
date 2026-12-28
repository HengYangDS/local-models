---
subject: local-models:decision:file-names-carry-no-date
role: decision
state: canonical
decision_id: DR-0004
decision_status: accepted
date: 2026-12-28
relations: {}
---

# DR-0004: File Names Carry No Date

Purpose: preserve why no tracked file name carries a date and why host-private paths stay out of
a public repository.

## Context

The repository is public. The owner found that tracked files still began with a date prefix
(measurement records, retrospectives, plans, shortlists) and that tracked documents named
host-private paths and private repositories. A reader of a public repository sees a file name
before the page, and a date prefix sorts the tree by day of work rather than by subject.

## Decision

- No tracked file name carries a date anywhere in its name. A date lives in the page title and
  text.
- A renamed page's frontmatter subject drops the date prefix.
- Amended 2026-12-29: daily retrospectives, working plans and superseded snapshots are not
  tracked at all, and no tracked file name carries a date anywhere; see
  [DR-0005](dr-0005-public-product-boundary.md).
- OpenSpec archive directories keep their tool-generated `YYYY-MM-DD-<change>` names; they are
  read by the OpenSpec tool and are not renamed.
- Tracked documents use neutral words instead of host-private paths or private-repository names.
  Three things stay as they are: the catalog's `~` paths that `doctor` reads and the host runtime
  paths it names; the evidence directory name `build/evidence/local-ai-evals/` that recorded
  paths point at; and the OpenSpec archive under `openspec/changes/archive/`, whose content is
  tool-owned history kept as written (only its directory names are exempt by name).
- A dated record keeps the historical repository names it was written with.

## Alternatives Rejected

- Keeping dates in file names for chronological sorting: Git history and the page title carry
  the date; the file tree is organised by subject.
- Renaming the OpenSpec archive directories: the tool owns those names.

## Consequences and Boundary

- Renaming breaks links to old file names; every link is rewritten and checked, and Git keeps the
  old names.
- A new page is named for its subject; its date goes in the title.

## Evidence and Revisit

The change is `openspec/changes/remove-date-prefixes/`.
