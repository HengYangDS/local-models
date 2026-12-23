## Context

The repository pins ETHOS 0.2.0-beta.18 in `.config/mise/config.toml` and `.config/mise/mise.lock`.
ETHOS 0.2.0 is the first stable release after beta.18 (tag `v0.2.0`, peeled to `4521849e`;
installed runtime digest `2e61104bf81e7deb`). The repository's `release-0-1-0` Change has just
released `v0.1.0`; the accepted head `64e490b` is both `dev` and `main`.

## Goals / Non-Goals

**Goals:** the pinned ETHOS is 0.2.0 with its lock entry and attestation, the hook runtime is
0.2.0, the paradigm report on the lane head has no required gap, and the proven Change lands and
publishes `dev`.

**Non-Goals:** adopting the CLI Surface contract for `local-models` (not requested); changing
the release tags, version, or any source code; moving `main` off the `v0.1.0` release.

## Decisions

- **One pin move, beta.18 to 0.2.0.** `mise lock` regenerates the lock from the release assets;
  `mise install --locked` confirms the installed runtime.
- **Runtime selection through a lane receipt.** `ethos hook install --runtime <0.2.0 runtime>
--reason ...` writes the `successor` receipt under `.git/ethos/receipts/runtime-selection/`
  and moves `CURRENT` to 0.2.0 while the accepted branch still pins beta.18; landing the Change
  and the next transition close the receipt.

## Risks / Trade-offs

- The new stable ETHOS is newer than the one the previous Change proved on; the full proof in
  this Change runs on 0.2.0, so any new gate it reports is found here.
