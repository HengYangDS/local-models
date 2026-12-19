## Context

`llama_reasoning.py` asks the math question once per Qwen4 `reasoning_effort` level through
llama-server's chat-template arguments. The Qwen4 template (in the package's GGUF metadata,
lines 94 to 111) reads both `enable_thinking` and `reasoning_effort`: with `enable_thinking`
absent the level decides; with `true` it refuses `off`; with `false` it refuses every level but
`off`. llama-server 1.2.0's `--reasoning` option defaults to `auto` ("detect from template"), and
the failed run's log shows the template receiving `enable_thinking=true` for a request that did
not send it.

## Goals / Non-Goals

**Goals:** every level of the run reaches the template as the pair it accepts, so `off` is
measured.

**Non-Goals:** starting the server with `--reasoning off` for one level, which would need a
second server and a second load for the same package.

## Decisions

- **Send the pair.** `template_arguments(effort)` sends `enable_thinking` as `effort != "off"`
  beside `reasoning_effort`. The three thinking levels send `true`, which is what the server
  already passed, so their measurements are unchanged; `off` sends `false`.

## Risks / Trade-offs

- A template that reads `enable_thinking` but not `reasoning_effort` is already refused before
  the first request, so the explicit `enable_thinking` cannot turn a missing level into a
  measured one.
