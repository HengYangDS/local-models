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

### Review findings

An independent review of `8b17c64..efbae3a` on 2026-12-19 reported eighteen findings; each is
answered in code:

1. llama-server reuses the cached prefix of the previous prompt, so an edge needle's
   `prompt_n` counted only the uncached tail. `ask` sends `cache_prompt: false`, and rows record
   `cached_tokens` from `timings.cache_n`.
2. The code runner limits the module and each test call to one second with `SIGALRM` (an
   exception outside `Exception`, so a model's `except Exception` does not swallow it), prints
   each result on its own marked line as it finishes, and runs in a temporary directory.
3. The units-digit check strips `*`, `$`, `\boxed{` and braces and reads the last claim.
4. A label passes only when the first number after it is its value.
5. The bar count refuses `14 根` and `第 4 根` and accepts `数量：4`.
6. Tests run when `chunk` was defined before the module raised, and results are read from
   marked lines only.
7. `run_llama` reads the kill reason and swap peak after the server has stopped.
8. An Ollama target that is still resident after the unload stops the targets after it.
9. Each target runs inside its own `try`; the report is written in a `finally`.
10. A target with no answered case, or one the watchdog stopped, carries an `error`.
11. Rows record `finish_reason` (`done_reason` for Ollama), and long-context rows keep the
    reasoning text and its length; one parser, `llama_smoke.parsed`, reads every completion.
12. `llama-reasoning` reads the chat template from `/props`, records its sha256, and refuses a
    template without `reasoning_effort`.
13. `signal_group` waits up to a second for the leader instead of polling it, because `poll()`
    reads None while another thread holds the wait lock; `serving` joins the watcher before it
    stops the group.
14. An Ollama target reads the memory stop line before each case, records its swap peak and
    kill reason, and unloads when the line fires.
15. Every record binds `sources`, the sha256 of each script that produced it, which replaces
    the rubric's own hash.
16. The live-replay test states the expected judge table literally.
17. The pattern of the ten-needle question, `ZQ-Nxx-xxxx`, is not an invented code.
18. A fence tagged `python3` or with spaces before the language name is recognised.

## Risks / Trade-offs

- [A model that writes the digit as `一` loses the point] -> Accepted; both runs wrote `1`.
- [A guard that raises another exception type fails] -> Accepted; `ValueError` is the type for a
  bad argument value.
