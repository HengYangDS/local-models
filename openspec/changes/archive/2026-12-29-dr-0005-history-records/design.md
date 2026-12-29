## Context

DR-0005 puts daily work records, working plans and superseded snapshots outside the tracked
repository. The owner then directed that the copies kept in local evidence under
`build/evidence/` and in Git history be deleted as well, so the records must no longer say
that either place keeps them.

## Goals / Non-Goals

**Goals:** every tracked statement about where the retrospectives, plans and snapshots live
matches the repository after that removal.

**Non-Goals:** any other wording; the rewrite of the Git history itself or the OpenSpec
archive.

## Decisions

- The owner's later direction is recorded as an amendment inside DR-0005 rather than a new
  decision record, as DR-0004 does for its amendment.
- The Decision bullet gains the amendment sentence, the Consequences bullet states the
  removal in place, and the Evidence section names this change.

## Risks / Trade-offs

- GitHub can still serve a pre-rewrite commit by its hash until those objects are cleaned up;
  the records say the rewritten history does not carry the files, which is what the branches
  and tags show.
