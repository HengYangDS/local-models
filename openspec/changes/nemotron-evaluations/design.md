## Context

Both scripts start `llama-server` on a catalog `llama-cpp` package. The Nemotron chat template
(in the package's GGUF metadata) sets `enable_thinking` to true when the caller leaves it out and
opens the reply with `<think>` when it is true, `<think></think>` when it is false; it has no
effort levels. Its architecture is a Mamba hybrid with eight attention layers of two key-value
heads each, so its key-value cache at a 163,840-token window is about 1.3 GiB (8 layers x 2 x 2
heads x 128 x 2 bytes = 8 KiB a token), small beside its 68.5 GiB of weights.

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
- **One table of switches.** `SWITCHES` names each switch with its levels and the template
  arguments of one level. `reasoning_effort` is read first because a template that has it also
  reads `enable_thinking`; adding a switch is one entry. Requested levels are parsed before the
  server starts, so an empty `--efforts` costs no load, and checked against the switch once the
  template is read.

## Risks / Trade-offs

- A later Qwen4 long-context run fills 131,072 tokens, about 15 % more than the run of
  2026-12-19, so the two are not the same measurement; the record of that run says it filled
  about 114,400 tokens.
- A template that names `enable_thinking` without using it would be asked at two levels that
  render the same prompt; the rows' prompt token counts would show it.
