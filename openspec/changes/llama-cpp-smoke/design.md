# Design

## Context

See proposal.md - Why. The new script has to be a measurement script under the text-generation
capability's `scripts/`, declared as a `Script` in its `EVALUATIONS`, standard library only (plus
the shared core modules), parseable as Python 3.11, and heavy so `local-models eval` refuses to
start it outside a host ticket. Before writing it the capability was surveyed: `tool-survey
"llama.cpp llama-server GGUF 文本模型冒烟测量脚本"` on 2026-12-18 found no installed skill, CLI or
library that starts a model, asks the four prompts and reports tokens, speed and resident size;
`llama-server` itself serves the API and prints its own log, not those numbers.

## Goals / Non-Goals

- Goal: `local-models eval text-generation llama-smoke <model>` loads one catalog `llama-cpp`
  package inside a host ticket, reports whether it answers the four prompts and how fast, and
  stops itself when the host's memory stop line is crossed.
- Non-goal: judging answer quality, comparing models across tickets, long context, changing
  the Ollama smoke script or adding a server that stays running.

## Decisions

- **The script runs its own server.** Like the video and OCR evaluations, the measurement starts
  and stops the model it measures (`llama-server` at the `llama-cpp` runtime's `location`, on a
  free local port with `--host 127.0.0.1`, `-c` 8192, `-ngl` 99, `--jinja`, `--no-webui`), so a
  ticket names one command and the server's log sits beside its evidence. `--port` and `--ctx`
  override the defaults. The model is named by its catalog name; its `weights` package is looked
  up under `build/runtime/models/text/` and its files are the GGUF names starting with the
  model's `id` (the first shard of a split model) plus `mmproj-*.gguf` when present.
- **Same four prompts as `smoke.py`.** `zh-short`, `math`, `code` and `vision` are copied
  verbatim so a number from the Ollama script and a number from this one come from the same
  questions. A case whose image or projector is missing is skipped and named as skipped. The
  vision case sends the loose test image as a `data:image/png;base64,` URL; the request is
  `/v1/chat/completions` with `max_tokens` 700, `temperature` 0.7 and `top_p` 0.8.
- **Numbers come from the running server.** Token counts and rates are `llama-server`'s own
  `timings` (falling back to `usage`), wall time is measured around the request, and resident
  size is `ps -o rss=` of the server process after each case, with the peak kept. The evidence
  JSON also names the model's pinned revision, its licence, the exact command and the start
  time. `build/evidence/text-generation/llama-smoke-<model>.json` and `.log` are overwritten by
  the next run of the same model.
- **The watchdog is the host's rule, shared.** A thread samples `host.swap_used_mib()` and
  `host.pressure_level()` every 5 s from before load until the server stops; swap unreadable,
  swap at or above `SWAP_STOP_MIB` (32 GiB), or pressure level 2 or more stops the server's
  process group and records `kill_reason` (`swap-unreadable`, `swap`, `pressure`, or
  `load-timeout` after 1800 s without `/health`). The kill helper `stop_group`, already written
  and tested for the video evaluation, moves from `video_generation/scripts/process_group.py`
  into `local_models.core.host`; `video_eval` imports it from there. One copy, one place, and
  measurement scripts still import only the four shared core modules.
- **Statuses.** The script exits non-zero when the server never became ready (naming the
  `kill_reason` or exit status) or when every case failed; the JSON report is written in both
  cases before exiting.

## Risks / Trade-offs

- [The script's numbers differ from the Ollama script's even with the same prompts: different
  quantization and engine] -> the evidence records the command and precision; the two are not
  compared as the same setting.
- [A future llama.cpp renames a flag or a `timings` field] -> the script only relies on
  `-m`, `-c`, `-ngl`, `--host`, `--port`, `--jinja`, `--no-webui`, `--mmproj`, `/health` and
  `/v1/chat/completions`; a missing `timings` falls back to `usage` and prints `?` for rates.
- [Tests spawn Python subprocesses that open a local port] -> the fake server and wrapper live
  under the test's `tmp_path`, the port is the kernel-assigned one, and the watchdog test kills
  it at swap over the limit; no model or weight file is read.

## Migration Plan

Code and tests only; revert the commit to undo. `stop_group` keeps its name, signature and
behaviour, so `video_eval` and its tests need only the import change.
