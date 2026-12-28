## Context

The repository is public and is positioned as a product: the catalog of local models on one
workstation, the `local-models` command that checks the catalog and runs the evaluations, and
the documentation of each conclusion with its evidence. The tracked tree still held work
records that describe the process rather than the product: one daily retrospective per day of
work, the working plans that tracked their progress, two superseded snapshots, and three
private repository names. The previous change moved the date to the middle of the
retrospective file name, which the owner judged still a date in the file name.

## Goals / Non-Goals

**Goals.** Tracked docs hold only the product's documentation: reference, guides, governance,
decisions and research (candidate surveys and dated measurement records). No tracked file name
carries a date anywhere. Work records live in local evidence. Private repository names are
neutral wording. The publication role matches the public repository.

**Non-Goals.** Changing the catalog, the command, the evaluations, the measurement records or
their numbers; renaming OpenSpec archive directories, which the OpenSpec tool owns.

## Decisions

- **The tracked repository is the product.** Daily retrospectives, working plans and superseded
  snapshots are local work records; they move to `build/evidence/` (ignored by Git) and leave
  the tracked tree. Git history keeps the copies that were tracked.
- **No date in any tracked file name.** A date lives in the page title and text; OpenSpec
  archive directories keep the tool's `YYYY-MM-DD-<change>` names.
- **Neutral wording for private repositories.** The consumers page and the data-department
  survey describe the three private repositories without naming them, as DR-0004 already
  required.
- **Public publication role.** The GitHub peer declares `public_distribution`, and the
  publication specification states both the public and the private case.

## Risks / Trade-offs

- Links from capability pages and research pages to the removed snapshots and plans are
  rewritten to the current page or dropped.
- A reader who wants the work history reads Git history or the local evidence; the tracked
  repository no longer carries it.
