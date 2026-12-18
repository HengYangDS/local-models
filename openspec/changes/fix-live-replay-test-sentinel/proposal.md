# Proposal

## Why

The full proof of `expand-local-model-survey` on 2026-12-18 blocked at gate `behavior` on one
test, `test_scratch_home_ignores_stray_files_and_strips_judge_subtables` in
`tests/capabilities/instruction_extraction/test_live_replay.py`. The test writes a fake old
`[judge]` command `"old"` and asserts `"old" not in config`, but the rewritten `[judge]` table
names the running interpreter, and under the proof that interpreter is a venv under
`/var/folders/...`, which contains the letters `old` in `folders`. The assertion tests the
path, not the rewritten configuration; `mise run check` passes because its interpreter lives
under the worktree.

## What Changes

- The test's fake old command becomes a sentinel that cannot occur in an interpreter path, and
  the assertion checks that sentinel. No production code changes.

## Capabilities

### New Capabilities

None: a test-only change; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `tests/capabilities/instruction_extraction/test_live_replay.py` only.
