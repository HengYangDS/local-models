## Context

`llama_reasoning.py` asks the math question once per Qwen4 `reasoning_effort` level through
llama-server's chat-template arguments. The Qwen4 template (in the package's GGUF metadata,
lines 94 to 114) reads both `enable_thinking` and `reasoning_effort`: with `enable_thinking`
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
  already passed, so their rendered prompts are unchanged; `off` sends `false`.

### Review findings

An independent review of d200438 on 2026-12-19 reported five findings; each is answered:

1. No test checked that the real `ask` sends a template argument set whole; a merge of `think`
   into it would bring the HTTP 500 back with every test passing. `test_llama_smoke.py` now
   sends the `off` pair through `ask` to a local server and checks the body.
2. No task proved the goal. The proof is a real run, which needs the package's weights in the
   main checkout and so can run only after this Change lands; the Change that records the
   measurements reruns the evaluation under a host ticket and is done when the `off` row has
   no error.
3. The docstring said a template without `reasoning_effort` runs one default mode under four
   labels; it now says the levels would not select different efforts.
4. The design said the thinking levels' measurements are unchanged; it now says their rendered
   prompts are, since sampling at temperature 0.7 differs from run to run.
5. The template's thinking settings end at line 114, not 111.

## Risks / Trade-offs

- A template that reads `enable_thinking` but not `reasoning_effort` is already refused before
  the first request, so the explicit `enable_thinking` cannot turn a missing level into a
  measured one.
