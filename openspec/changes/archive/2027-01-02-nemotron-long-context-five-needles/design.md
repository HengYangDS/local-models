## Context

On 2026-12-26 `llama-long-context` on the Nemotron package found `edge-00` and was stopped on
memory pressure during `edge-10`. Seven waiters ran from 2026-12-30 to 2027-01-01 without
logging the 89,000 MiB threshold. After a machine reboot on 2027-01-02 the four Hindsight
launchd services were unloaded and the ticket was queued.

## Goals / Non-Goals

**Goals:** record what the single 2027-01-02 ticket measured, including the ten-needle case
that was stopped.

**Non-Goals:** retrying the ten-needle case; changing the script or the catalog.

## Decisions

- **One ticket, one run of all six cases.** The script has no `--only`; the ticket ran the
  six cases and the watchdog stopped the server on pressure during `multi-10`.
- **Record the ticket's numbers as one observation.** The evidence rules compare nothing
  across tickets.

## Risks / Trade-offs

None material: a record of a measurement.
