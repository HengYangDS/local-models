---
subject: local-models:decision:public-product-boundary
role: decision
state: canonical
decision_id: DR-0005
decision_status: accepted
date: 2026-12-29
relations: {}
---

# DR-0005: The Tracked Repository Is the Public Product

Purpose: preserve what the tracked repository holds as a public product, and why daily work
records, working plans and superseded snapshots stay outside it.

## Context

After [DR-0004](dr-0004-file-names-carry-no-date.md) the repository still tracked a daily
retrospective for each day of work, the working plans under `docs/plans/` and two superseded
snapshots under `docs/research/workstation/`. The owner said a daily retrospective in a tracked
file does not fit a repository that is a public product, that a date moved to the middle of a
file name is still a date, and that the repository's position should be read from what a public
product offers rather than from the work log. The other repositories this host governs track no
daily work records: they track the product, its documentation and its evidence.

## Decision

- The tracked repository is the product: the catalog (`catalog/`), the `local-models` command
  and the evaluations (`src/local_models/`, `fixtures/`), and the documentation — reference,
  guides, governance, decisions and research (candidate surveys and dated measurement records).
- Daily retrospectives, working plans and superseded snapshots are local work records. They
  are not tracked; they stay in local evidence under `build/evidence/` (ignored by Git), and
  Git history keeps the copies that were tracked before this decision.
- No tracked file name carries a date anywhere in its name. A date lives in the page title and
  text; OpenSpec archive directories keep their tool-generated names.
- Tracked documents describe private repositories without naming them, as DR-0004 states.
- The GitHub publication peer declares the role `public_distribution`, because the repository
  is public.

## Alternatives Rejected

- Renaming a retrospective so its date follows the subject: the file name still carries a date,
  and the work log still does not belong in the tracked product.
- Keeping the plans and snapshots with `role: history`: they record the work process, not the
  product, and their links to the retrospectives would be left dangling.

## Consequences and Boundary

- The retrospectives, plans and snapshots leave the tracked tree; Git history keeps them and
  local evidence keeps a working copy.
- Pages that cited them link to the current reference page, guide or research page instead.
- A new working record goes to `build/evidence/`, not to `docs/`.

## Evidence and Revisit

The change is `openspec/changes/public-product-boundary/`.
