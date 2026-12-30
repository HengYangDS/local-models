## 1. Declare the mirror

- [x] 1.1 `.ethos/release.toml`: the `[release]` table gains `mirror = "accepted_ff"`; done when `ethos status` passes and the following closeout fast-forwards `main` to the accepted head.

## 2. Verification

- [x] 2.1 The closeout of this Change moves local `main` to the accepted head; `ethos publish --ref dev --ref main` then derives one receipt.

## Workflow follow-up

- Full proof on the archived head under a host ticket, land on `dev`, closeout, publish to GitHub.
