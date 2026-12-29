---
subject: local-models:guide:rewriting-history
role: how-to
state: canonical
relations:
  informed_by: ../decisions/dr-0005-public-product-boundary.md
---

# Rewriting the repository history

How to remove tracked paths from the whole history of this repository and confirm the result.
DR-0005 decided that work records are not tracked; the copies already in history were removed
with the steps below.

## What ETHOS does and does not do

- `ethos lane repair-signature --rebuild` replaces text inside paths recorded in its
  transform list and refuses to change tree entry names; it cannot delete a file.
- `ethos publish --rebuild` publishes a rebuilt history into an empty peer; it is not a
  rewrite tool.
- A plain `git filter-repo` in a mirror clone performs the deletion, and it strips every
  commit and tag signature.

## Steps

1. **Inventory every path in all history.** Compare the paths of the whole history with the
   paths at the branch heads, with `git -c core.quotePath=false log --all --name-only`; old
   directories and non-ASCII names are easy to miss because they no longer exist at the head.
2. **Rewrite in a mirror clone.** Run `git filter-repo --invert-paths` once, with one
   `--path` for each path found in step 1. Before anything is pushed, confirm that the
   rewritten branch heads have the same tree as the old ones; the paths were already absent
   at the heads, so only the history changed.
3. **Re-sign every commit and tag.** `filter-repo` leaves `%G?` as `N`. In the mirror,
   re-create each commit with `git commit-tree -S`, feeding the original commit message on
   standard input and keeping the original author, committer and dates from the environment
   variables; the signing key comes from `user.signingkey`, not from the old committer.
   Re-create each tag with `git tag -s`, and check that `%G?` is `G` for every commit on every
   branch and for every tag.
4. **Open the ruleset for the push and close it again.** The repository ruleset forbids
   deletion and non-fast-forward updates on `dev` and `main` and has no bypass actor. Save the
   ruleset with `gh api`, update it to `disabled`, push, and set it back to `active` at once.
   Keep the ETHOS `core.hooksPath` set: an unset hook path lets later pushes through a check
   that should have refused them. For refs that ETHOS does not publish, such as a rewritten
   tag, a one-time `git push --no-verify` is the bootstrap; ordinary branch pushes go through
   `ethos publish`. Read `git ls-remote origin` before every push, so a stale local branch is
   never pushed in place of the remote one.
5. **Confirm the push.** Remote refs equal the local refs, GitHub reports the head commit as
   verified, and `ethos status` reports pass.
6. **Remove unreachable objects from GitHub, if they must be gone.** GitHub still answers a
   pre-rewrite commit by its hash after step 5. Removing those objects means deleting and
   recreating the repository: first inventory the description, default branch, rulesets,
   releases, tags, collaborators, hooks, deploy keys, secrets, variables, environments, Pages
   and merge settings; delete the repository; create it public with the same description
   (the wiki setting defaults to on, so set it off); push the tag first, then `main` and `dev`
   (a fresh remote has no trusted baseline, so the ETHOS pre-push check refuses them: use
   `--no-verify` once); recreate the ruleset; confirm an old commit hash returns 422 and
   `ethos status` passes.
7. **Align `main` afterwards, if it must be aligned.** ETHOS admits a move of `main` only to
   the accepted head under a release tag. Make a Change that raises `VERSION` and updates
   `CHANGELOG.md`, land it and run the full proof, close out to `dev`, then run
   `ethos land --release` with `--expect-head`, `--release-head`, `--apply` and `--authorize`.
   Probe `refs/heads/main` and the new tag one at a time with `ethos publish --probe-remote`
   and apply each receipt; both refs in one probe is refused as a ref-kind mismatch.

## What the confirmations catch

- A first pass that deleted only the newest path list left older directories and non-ASCII
  names behind; step 1 exists for that.
- A rewritten tag pushed without re-signing, or a branch whose signatures were stripped.
- A local `main` that lagged behind the remote and was pushed as if it were the remote head.
- A ruleset or a hook path left disabled after the push.
