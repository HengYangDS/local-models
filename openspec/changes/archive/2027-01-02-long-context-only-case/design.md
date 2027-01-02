## Context

On 2027-01-02 ticket 29078 ran the six `llama-long-context` cases on the Nemotron package; the
watchdog stopped the server on memory pressure at 9 % of the ten-needle prompt. The next
attempt should run only `multi-10`.

## Goals / Non-Goals

**Goals:** an option to run one named case; an unknown name refused before the model loads.

**Non-Goals:** changing the default run; changing the prompts or the scoring.

## Decisions

- **`--only NAME` filters the existing case list.** The names come from `cases()`, so the
  refusal lists them before the model loads; the report gains an `only` field.

## Risks / Trade-offs

None material: an option and a test.
