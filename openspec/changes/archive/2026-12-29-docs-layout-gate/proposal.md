# Gate the docs tree to its role homes

## Why

DR-0005 took daily retrospectives, working plans and superseded snapshots out of the tracked
tree, but nothing in `mise run check` stops a page from being added back outside the role homes
`docs/README.md` declares. The layout survived only by manual cleanup, and the same gap let
those work records be tracked in the first place.

## What Changes

- A test asserts that the top-level entries of `docs/` are exactly the role homes and
  `README.md`, and that every Markdown page under `docs/` declares `subject`, `role` and
  `state` in its front matter.
- `CHANGELOG.md` records the new check under `[Unreleased]`.

## Capabilities

### New Capabilities

None: a test over the documentation layout; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `tests/core/test_docs_layout.py`
- `CHANGELOG.md`
