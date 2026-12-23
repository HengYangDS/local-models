## Context

`doctor` compares each declared runtime version and each consumer's pin, setting and started
file with the host. A consumer is a project that runs a local model today.

## Goals / Non-Goals

**Goals:** `doctor` reports no difference, and no current page says that symphron runs the
sidecar.

**Non-Goals:** retiring the sidecar, its evaluations or the `instruction-extraction`
capability, which is the owner's decision; measuring any model again on the new releases;
changing symphron.

## Decisions

- **Remove the consumer, keep the capability.** The catalog already chooses models for
  `music-generation` and `video-generation` with no consumer, so a capability without one is a
  valid state.
- **Move the lost check into the suite.** `doctor` compared the sidecar's `DEFAULT_MODEL` and
  `KEEP_ALIVE` with the catalog only because symphron's entry named them. Its evaluations still
  call the shared Ollama runner, so one test makes the same two comparisons. Declaring this
  repository as its own consumer was rejected: nothing here runs the sidecar outside an
  evaluation.
- **Say which release was measured, not which is pinned.** Three pages called 0.6.12 or 0.8.5
  "the pinned" release, and one said that the host has it. Each sentence now names the release
  of the measurement only, so the next upgrade leaves it true.

## Risks / Trade-offs

- No measurement was repeated on mlx-audio 0.6.13, mlx-vlm 0.8.6 or hindsight-embed 1.4.0.
  `doctor` checks the version and that the module loads, not the results.
- `doctor` no longer compares the sidecar's `draft_num_predict` with Hindsight's. The catalog
  declares no value for it, so the test has nothing to hold it to; a difference would make
  Ollama reload the runner while an evaluation runs.
- No consumer declares `runs` any more, and Hindsight is the only declared sender of
  `draft_num_predict`, so those two checks of `doctor` have nothing to compare today. Both stay
  for the next consumer that needs them; removing them would be a separate Change.
- `live-replay` runs only against symphron 0.5.0. This Change says so and does not port it,
  because whether the sidecar has a future is open.
