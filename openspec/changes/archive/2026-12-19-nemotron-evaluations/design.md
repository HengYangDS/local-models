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
evaluation measures the thinking switch each template has, and refuses what it cannot measure; a
llama.cpp load starts only when it fits beside what the host already holds, as the owner set for
this host (other work runs on it, so a GPU task does not take all of its memory).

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
  question. A switch one of whose levels the server refuses to render ends the search with a
  refusal that keeps the server's own message: the template reads that switch, so falling
  through to `enable_thinking` would measure less than the template offers; at llama.cpp 7b923e60a that endpoint runs the same `oaicompat_chat_params_parse` as
  `/v1/chat/completions` (`server-context.cpp:6435`), so the rendered prompt is the one asked.
  Matching the switch's name in the template text would take a name in a comment for a switch,
  and token counts cannot catch it afterwards: Nemotron's on and off generation prompts are both
  six tokens. `/props` reports `chat_template_caps.supports_reasoning_effort` from actual use,
  but for that one switch only. The record keeps each level's rendered prompt and why each
  earlier switch was passed over. Adding a switch is one entry. Requested levels are parsed
  before the server starts, so an empty `--efforts` costs no load, and checked against the switch
  once it is chosen.
- **A load that does not fit is not started.** `llama_smoke.serving` compares the files the
  server loads (the main GGUF's shards, named for the model id, and the projector; not every
  GGUF in the package directory) plus `LOAD_MARGIN_MIB` (8 GiB) with `host.available_mib()`: free, file-backed and
  purgeable pages from `vm_stat`, the memory a load can take without the kernel compressing or
  swapping another process. A refused run yields no child and a `kill_reason` that names both
  figures, so every llama.cpp evaluation reports it as "server not ready". The pressure
  watchdog stays for what grows during a run; it samples every five seconds, and the 12:19 run
  shows a load of this size outruns it. Surveyed first: `tool-survey` found no skill or CLI for
  it; `llama-server --fit` fits unset arguments to the device's working set, which on unified
  memory does not count other processes, and the harness sets `-c` and `-ngl` itself. At 13:10
  the reading was 62,088 MiB: Qwen4 Q8 (46.2 GiB of files) fits, Nemotron (68.8 GiB) does not.
- **The check covers llama.cpp loads only.** `music_eval.py`, `video_eval.py` and the Ollama
  targets of `answer-score` keep the pressure watchdog without a check before loading: Ollama
  loads and keeps models itself, and the music and video peaks come from their decode windows,
  not from a file size. A check for them would join at `host.available_mib()` with their
  measured peaks; none is built here, since no measurement in this Change needs it.
- **One POST helper.** `llama_smoke.post` sends a JSON body and returns the response object;
  `ask`, the `/tokenize` count and `/apply-template` use it.

## Risks / Trade-offs

- A later Qwen4 long-context run fills 131,072 tokens, about 15 % more than the run of
  2026-12-19, so the two are not the same measurement; the record of that run says it filled
  about 114,400 tokens.
- The margin is one figure for every model; a model whose key-value cache at its window exceeds
  it would need its cache counted. Whether 8 GiB covers the compute buffers at a 163,840-token
  window is not measured; the first Nemotron long-context run's resident size will show it. File-backed pages include some in active use, so the reading
  can overstate what a load gets; the watchdog still stops a run that pushes pressure to 2.
- A switch is judged by the prompt rendered for one user message. A template that reads a switch
  only for another shape of conversation (a system message, tools) would have it passed over;
  `passed_over` in the record names it.
