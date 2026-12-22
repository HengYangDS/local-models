## Context

The repository pins ETHOS 0.2.0-beta.15 in `.config/mise/config.toml`, and `.config/mise/mise.lock`
binds the assets. `screen-surface` (`2026-12-21`) moved every diagnostic to the screen logger on
standard error and left `judge.py` as the one module writing standard output; its design records
the `[screen] modules` declaration as the follow-up of the Change that raises the pin. The
2026-12-22 fleet scan on ETHOS dev reports this one gap in the repository.

## Goals / Non-Goals

**Goals:** the pinned ETHOS accepts the declaration, `.ethos/profile.toml` names the modules that
write to the screen, and `ethos status --json` on the bumped tool reports no paradigm gap.

**Non-Goals:** changing `judge.py` or any other source file; adopting the CLI Surface contract,
which is not in 0.2.0-beta.18.

## Decisions

- **One pin raise, to 0.2.0-beta.18.** It is the first release whose profile model has the
  `screen` policy; the lockfile is regenerated from the release assets by `mise lock`.
- **`[screen] modules` names both screen writers.** `src/local_models/core/screen.py` is the
  presentation module for standard-error diagnostics, and
  `src/local_models/capabilities/instruction_extraction/judge.py` is the single-file sidecar
  whose answer document is its standard output. The profile names them so the scan accepts both
  and reports the rest of the repository clean.

## Risks / Trade-offs

- The bump changes the installed ETHOS to a newer beta; the repository's proof runs on it in this
  Change, and the archive does not downgrade the pin.
