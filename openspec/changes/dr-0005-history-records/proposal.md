# Record the removal of the work-record copies

## Why

After DR-0005 took the daily retrospectives, the working plans and the two superseded
snapshots out of the tracked tree, the owner directed that the local copies under
`build/evidence/` and the copies in Git history be deleted as well. The local copies were
deleted and the Git history was rewritten so that no commit carries those files. DR-0005,
`AGENTS.md` and `CHANGELOG.md` still say that local evidence or Git history keeps them.

## What Changes

- DR-0005 is amended: its Decision and Consequences state that the owner had the local copies
  and the copies in Git history deleted, and that the history was rewritten without them.
- `AGENTS.md` says where a new working record belongs, not that the existing ones remain in
  local evidence.
- `CHANGELOG.md` records the removal from local evidence and from the history.

## Capabilities

### New Capabilities

None: the change amends records; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/decisions/dr-0005-public-product-boundary.md`
- `AGENTS.md`
- `CHANGELOG.md`
- `openspec/changes/dr-0005-history-records/`
