## Context

`stop_group` in `src/local_models/core/host.py` is the one process-group stop of the heavy
scripts; `llama_smoke.serving` and `video_eval.run_clip` call it. It sends `SIGTERM` to the
group, polls the leader, checks the group with `os.killpg(pid, 0)` and sends `SIGKILL` after the
grace period, treating `ProcessLookupError` as "gone". A probe on this host on 2026-12-19 showed
`os.killpg(pid, 0)` raising `PermissionError` while the only member was an exited, unreaped
leader, and `ProcessLookupError` once it was reaped. In the failed run the server logged
`cleaning up before exit...` and exited between the leader's timed wait and the group check.

## Goals / Non-Goals

**Goals:** a group whose leader has exited reads as gone at any of the three signals; the rubric
scores the two answers the run showed to be correct as correct.

**Non-Goals:** other changes to the rubric; rescoring the failed run's rows by hand (the run is
repeated under the fixed rubric).

## Decisions

- **One signalling helper.** `signal_group(child, signum)` sends the signal and returns whether
  a member was left. On `PermissionError` it reaps the leader with `poll()`; when the leader is
  still running the error is a real refusal and is raised, otherwise the group is asked once
  more. `stop_group` uses it for `SIGTERM`, the check and `SIGKILL`, so the race is closed at
  each of them.
- **Units digit 1.** 3^100 = (3^4)^25 = 81^25 ends in 1. The check is the same pattern with `1`
  in place of `7`; the Chinese numeral is not accepted, because `为一个周期` would match it.
- **A guard may refuse.** The prompt asks for `n <= 0` to be handled, not for a value. `zero`
  and `negative` pass when `chunk` returns `[]` or raises `ValueError` whose message does not
  start with `range()`; an unguarded slice comprehension still fails `zero`, because the
  `ValueError` is `range()`'s.

## Risks / Trade-offs

- [A model that writes the digit as `一` loses the point] -> Accepted; both runs wrote `1`.
- [A guard that raises another exception type fails] -> Accepted; `ValueError` is the type for a
  bad argument value.
