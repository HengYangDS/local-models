## Context

`docs/guides/releasing.md` was written on 2026-12-30 before the repository declared
`[release] mirror = "accepted_ff"` in `.ethos/release.toml` (landed the same day in
`release-mirror-accepted-ff`). ETHOS's reference, `docs/reference/integration-and-release.md`
in the ETHOS repository, says that under this mirror the accepted closeout first aligns the
protected branches and the release command uses the accepted head for both exact coordinates
and creates the tag without advancing either branch.

## Goals / Non-Goals

**Goals:** the guide's closeout and release sections describe this flow.

**Non-Goals:** running a release; other sections of the guide.

## Decisions

- **Follow the ETHOS reference wording.** The two sections that change are closeout and
  release; the publish, confirm and retire sections do not change.
- **Name the two open ETHOS defects as the recovery.** A closeout whose landing first
  declares the mirror can leave `main` behind; running closeout again at the same head moves
  it. A closeout with a diverged mirror refuses; its cause is in `accepted_update.stderr`.

## Risks / Trade-offs

None material: a document correction.
