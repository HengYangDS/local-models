## Context

Both scripts start `llama-server` on a catalog `llama-cpp` package. The Nemotron chat template
(in the package's GGUF metadata) sets `enable_thinking` to true when the caller leaves it out and
opens the reply with `<think>` when it is true, `<think></think>` when it is false. It also reads
`medium_effort` (false by default): when true it appends `{reasoning effort: efficient}` to the
last user message, a second thinking level. It reads no `reasoning_effort`. Its architecture is a
Mamba hybrid with eight attention layers of two key-value heads each, so its key-value cache at a
163,840-token window is about 1.3 GiB (8 layers x 2 x 2 heads x 128 x 2 bytes = 8 KiB a token),
small beside its 67.1 GiB GGUF and 1.6 GiB vision projector.

## Goals / Non-Goals

**Goals:** a long-context prompt holds `--ctx` tokens of the model it is sent to; the reasoning
evaluation measures the thinking switch each template has, and refuses what it cannot measure.

**Non-Goals:** rerunning the Qwen4 long-context run under the new sizing; its record keeps its
114,400-token figure and says what it rests on.

## Decisions

- **The server counts.** `chars_per_token(base, filler)` sends the filler a hundred times over
  to `/tokenize` and divides its length by the token count. One request per run is enough, since
  every prompt is cut from the same filler; the needle sentences and the question add a few
  hundred tokens, which the 32,768-token headroom holds. The ratio is recorded so that a run's
  prompt size can be checked against its rows.
- **One table of switches, chosen by what the server renders.** `SWITCHES` names each switch
  with its levels and the template arguments of one level: `reasoning_effort` (Qwen4),
  `medium_effort` (Nemotron, with `enable_thinking`) and `enable_thinking` alone, the richer first
  because a template that reads one of the first two also reads `enable_thinking`. The switch is
  the first whose levels the server's `/apply-template` renders as distinct prompts for the math
  question; at llama.cpp 7b923e60a that endpoint runs the same `oaicompat_chat_params_parse` as
  `/v1/chat/completions` (`server-context.cpp:6435`), so the rendered prompt is the one asked.
  Matching the switch's name in the template text would take a name in a comment for a switch,
  and token counts cannot catch it afterwards: Nemotron's on and off generation prompts are both
  six tokens. `/props` reports `chat_template_caps.supports_reasoning_effort` from actual use,
  but for that one switch only. The record keeps each level's rendered prompt and why each
  earlier switch was passed over. Adding a switch is one entry. Requested levels are parsed
  before the server starts, so an empty `--efforts` costs no load, and checked against the switch
  once it is chosen.
- **One POST helper.** `llama_smoke.post` sends a JSON body and returns the response object;
  `ask`, the `/tokenize` count and `/apply-template` use it.

## Risks / Trade-offs

- A later Qwen4 long-context run fills 131,072 tokens, about 15 % more than the run of
  2026-12-19, so the two are not the same measurement; the record of that run says it filled
  about 114,400 tokens.
- A switch is judged by the prompt rendered for one user message. A template that reads a switch
  only for another shape of conversation (a system message, tools) would have it passed over;
  `passed_over` in the record names it.
