---
subject: local-models:guide:releasing
role: how-to
state: canonical
relations: {}
---

# Releasing a version

How to cut a release of this repository: raise `VERSION` and `CHANGELOG.md` in a Change, prove
it, close out `dev` (which also fast-forwards `main` under the `accepted_ff` mirror), sign the
tag, and publish `dev`, `main` and the tag. The steps are the ones used for 0.2.0 and 0.3.0,
with the closeout and release steps updated for the mirror declared in `.ethos/release.toml`.

## Make the release Change

Start a Work Lane and create an OpenSpec Change (for example `release-0-3-0`) with
`skip_specs: true`. Raise `VERSION` to the new version, with a trailing newline, and in
`CHANGELOG.md` move the `[Unreleased]` notes under `## [<version>] - <date>`, leaving
`[Unreleased]` empty. ETHOS derives the tag `v<version>` from `VERSION` and requires a
changelog heading that names that version. Choose the number by Semantic Versioning; a 0.x
minor release carries new features.

## Check, read, prove and land

Run `mise run check`, have the Change read by an independent reader, and tick the tasks. Then
archive the Change, queue one full proof ticket for the archive head, and land it:

```bash
ethos lane archive-change --change <id> --expect-head <tick head> --apply
ethos prove --full --execute --expect-head <archive head> --change <id>  # in one host ticket
ethos land --apply --authorize --expect-head <archive head>
```

## Close out dev

In the main checkout:

```bash
ethos land --closeout --apply --authorize --expect-head <old dev head> --candidate-head <archive head>
```

`dev` now equals the archive head. Because `.ethos/release.toml` declares
`[release] mirror = "accepted_ff"`, closeout also fast-forwards the protected release branch
`main` to the accepted head, so `main` equals `dev` too. If the Change being closed out is the
one that first declares the mirror, this closeout runs under the old policy and leaves `main`
behind; preview and apply closeout again at the landed head to move it:

```bash
ethos land --closeout --expect-head <landed head> --candidate-head <landed head> --json
ethos land --closeout --apply --authorize --expect-head <landed head> --candidate-head <landed head>
```

The repeat answers `accepted_current`. A closeout refused for a diverged release mirror names
a generic gap and prints its own apply; do not run that apply, and read the cause in
`accepted_update.stderr` of the result.

## Release: sign the tag

Preview, then apply with `--apply --authorize`:

```bash
ethos land --release --expect-head <accepted head> --release-head <accepted head> --apply --authorize
```

With the mirror, `main` already equals the accepted head, so both coordinates name the same
head and this command signs the tag `v<version>` without advancing either branch. If the
preview refuses because the mirror is behind, run the same-head closeout above; a diverged
mirror is refused there too.

## Publish the three refs

Probe each ref on its own, then apply its receipt:

```bash
ethos publish --ref <ref> --probe-remote --expect-head <head>
ethos publish --receipt <path> --receipt-sha256 <sha> --apply --authorize --expect-head <head>
```

Publish `refs/heads/dev`, `refs/heads/main` and `refs/tags/v<version>`. Probing `main` and the
tag together is refused as a ref-kind mismatch. Publish `dev` too: after closeout `origin/dev`
still points at the old head.

## Confirm the remote

```bash
git ls-remote origin refs/heads/dev refs/heads/main 'refs/tags/v<version>*'
ethos status
```

All three refs show the accepted head, with the tag's peeled object at the same head; `ethos
status` reports pass.

## Retire the Work Lane

Preview the retirement, then apply it:

```bash
ethos lane retire landed --branch work/<lane> --expect-head <head>
ethos lane retire landed --branch work/<lane> --expect-head <head> --apply --authorize
```

When it asks for a content review, confirm the worktree holds only ignored caches, `.venv` and
`build`, then take and apply the receipt:

```bash
ethos lane retire abandon --branch work/<lane> --review-content --reason-code content-review --reason "<why>" --json
```

The second command applies the receipt it returns, with `--receipt`, `--receipt-sha256`,
`--authorize` and `--apply`.

## What went wrong before this guide existed

- On 0.2.0, before the mirror was declared, `main` was behind `dev`, and ETHOS admitted a
  move of `main` only to the accepted head under a release tag; the release Change and
  `ethos land --release` were the way to move it.
- On 0.3.0 `origin/dev` was left at the previous head after closeout and had to be published
  after `main` and the tag.
- A shell left with its working directory inside the lane worktree makes the retirement refuse
  with `retirement_content_in_use`; end that shell first.
