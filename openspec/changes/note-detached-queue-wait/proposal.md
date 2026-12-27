## Why

On 2026-12-26 the first smoke-ticket wait of the Dory 2.0 run lost its queue place when a background
shell task was cut at 51 m 19 s (exit 130, no admission); a detached waiter was admitted after
33 m 56 s. `docs/guides/running-on-this-host.md` describes `queue-ticket.py` but not that it runs
the command in the foreground; the 12-27 retrospective's next step names this guide for the
note. The 12-27 retrospective records the finding and its correction.

## What Changes

- `docs/guides/running-on-this-host.md` notes that `queue-ticket.py` runs the command in the
  foreground under the ticket, and that in a background shell task that may be ended the helper
  is started detached (`start_new_session=True`, closed stdin) and waited for in the `--log`
  file in a separate loop.
- `CHANGELOG.md` records the guide note under Changed.

## Capabilities

### New Capabilities

None: a guide note; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/guides/running-on-this-host.md`
- `CHANGELOG.md`
