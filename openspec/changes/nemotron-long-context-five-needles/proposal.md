# Record the Nemotron long-context needle run of 2027-01-02

## Why

The 2026-12-26 run of `llama-long-context` on `nemotron-3.5-super-vl-120b-a12b-q4-0` found only
the needle at the start of the 131k-token prompt; the server was stopped on memory pressure
before the other five cases. On 2027-01-02 a window after a reboot let the run measure five of
the six cases.

## What Changes

- A research page records the 2027-01-02 ticket: the five single-needle cases found, the
  ten-needle case stopped on memory pressure, the timings and the ticket log.
- The text-generation reference page and `CHANGELOG.md` say so.

## Capabilities

### New Capabilities

None: measurements and their record; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/text-generation/nemotron-long-context-five-needles.md`
- `docs/reference/capabilities/text-generation.md`
- `CHANGELOG.md`
