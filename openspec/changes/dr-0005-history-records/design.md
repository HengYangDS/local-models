## Context

The tracked repository is the public product (DR-0005). The owner approved DR-0005, then
directed that the work-record copies in local evidence and in Git history be deleted too.
They were: the local directories were removed, and the Git history was rewritten with the
same trees at the tips, commits re-signed, and the branches and tag republished.

## Goals / Non-Goals

**Goals:** every tracked statement about where the retrospectives, plans and snapshots live
matches the repository after that removal.

**Non-Goals:** any other wording; the Git history of the rewrite or the OpenSpec archive.

## Decisions

- The owner's later direction is recorded as an amendment inside DR-0005 rather than a new
  decision record, as DR-0004 does for its amendment.
- The newer sentence is placed in the same Decision bullet and in the Consequences bullet it
  replaces, and the Evidence section names this change.

## Risks / Trade-offs

- GitHub can still serve a pre-rewrite commit by its hash until those objects are cleaned up;
  the records say the rewritten history does not carry the files, which is what the branches
  and tags show.
