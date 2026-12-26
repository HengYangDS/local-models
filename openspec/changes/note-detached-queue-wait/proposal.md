## Why

On 2026-12-26 the first smoke-ticket wait of the Dory 2.0 run lost its queue place when a background
shell task was cut at 51 m 19 s (exit 130, no admission); a detached waiter was admitted after
33 m 56 s. `docs/guides/running-on-this-host.md` describes `queue-ticket.py` but not that it waits
in the foreground, and the host admission record's session has confirmed the guide lives in this
repository. The 12-27 retrospective records the finding and its correction.

## What Changes

- `docs/guides/running-on-this-host.md` notes that `queue-ticket.py` waits in the foreground, and
  that in a background shell task that may end after about an hour the helper is started detached
  (`start_new_session=True`, closed stdin) and waited for in a separate loop.
- `CHANGELOG.md` records the guide note under Changed.

## Capabilities

### New Capabilities

None: a guide note; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/guides/running-on-this-host.md`
- `CHANGELOG.md`
