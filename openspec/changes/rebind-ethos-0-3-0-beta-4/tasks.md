# Tasks

## 1. Pin

- [x] 1.1 Move `"github:HengYangDS/ethos"` in `.config/mise/config.toml` from 0.3.0-beta.3 to
      0.3.0-beta.4 and regenerate `.config/mise/mise.lock` with native `mise lock`; done when the
      lock holds 0.3.0-beta.4 for the declared platforms and `mise lock --check --json` reports
      no problem. (2027-01-02: `MISE_LOCKED=false mise lock` wrote ETHOS 0.3.0-beta.4 into
      `mise.lock` for linux-arm64, linux-x64 and macos-arm64 and pruned the 0.3.0-beta.3 entry;
      `mise lock --check --json` reports no problem.)
- [x] 1.2 Rebind the repository runtime to 0.3.0-beta.4 with `ethos hook install` and record the
      rollback digest; done when `ethos status --json` reports 0.3.0-beta.4 with no required gap.
      (2027-01-02: `ethos hook install --root <lane> --runtime
~/.local/share/mise/installs/github-heng-yang-ds-ethos/0.3.0-beta.4/runtime/c702b6cd26cc4443
--reason "rebind-ethos-0-3-0-beta-4: pin moves to 0.3.0-beta.4 under R-68"` reported
      installed with runtime digest `c702b6cd26cc44437b1305e523e15da6ead111a96f13dd573f06c6488861ba95`;
      `ethos status --json` reports runtime 0.3.0-beta.4 with no required gap.)
- [x] 1.3 Record the move under `Unreleased` in `CHANGELOG.md`; done when the format check
      passes. (2027-01-02: the `[Unreleased]` `Changed` section of `CHANGELOG.md` carries the pin
      move; the Prettier check reports pass.)

## 2. Verification

- [x] 2.1 Check the repository on 0.3.0-beta.4; done when `mise run check` passes and
      `ethos prove --readiness --execute` passes. (2027-01-02: `mise run check` exited 0 with
      all 6 activities complete; `ethos prove --readiness --execute` reports pass with no
      required gap.)
