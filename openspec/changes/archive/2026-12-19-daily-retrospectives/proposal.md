## Why

The shared execution rules ask for one deep retrospective a day for each project with work, kept
in the project's own record. In this repository that record is `docs/research/workstation/`. The
last one recorded there is of 2026-12-16. The retrospective of 2026-12-17 was written but left as
a local draft under `build/`, and none was written for 2026-12-18 or 2026-12-19. The 2026-12-19
retrospective also finds that a repository rule was too narrow: it asked for a third-party
tool's source to be read before a conclusion about how the tool behaves, but three requests built
on an assumed behaviour failed that day.

## What Changes

- The 2026-12-17 retrospective is recorded from its draft. Besides formatting and its front
  matter's `role`, its only edits are an English rendering beside the owner's quoted words and the
  12-16 root causes named by that page's English headings.
- A retrospective of 2026-12-19 covers 2026-12-18 and 2026-12-19, reads the 2026-12-17 page's
  risks again, and traces the day's failures to their causes.
- The rule in `AGENTS.md` also covers a request or an input that depends on how a third-party
  tool behaves.

## Capabilities

### New Capabilities

None: dated records and one rule; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/workstation/2026-12-17-retrospective.md`
- `docs/research/workstation/2026-12-19-retrospective.md`
- `docs/research/workstation/README.md`
- `AGENTS.md`
