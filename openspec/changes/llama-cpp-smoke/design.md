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
  model's `id` (the first shard of a split model) plus `mmproj-*.gguf` when present. A model
  without a package name, or whose package directory is absent, is refused before any server
  starts.
- **Readiness is ours, not just any server on the port.** The load loop first checks that the
  child is still running, then for `/health` 200, then that `/props` reports `model_path` equal
  to the chosen GGUF; a different server already listening on `--port` is never measured as this
  model. SIGTERM and SIGHUP raise `SystemExit`, and the `try/finally` that stops the process
  group starts right after `Popen` and covers starting the watchdog thread, so no exit path
  leaves the server running.
- **Same four prompts and thinking flags as `smoke.py`.** `zh-short`, `math`, `code` and
  `vision` are copied verbatim so a number from the Ollama script and a number from this one
  come from the same questions. The request is `/v1/chat/completions` with `max_tokens` 700,
  `temperature` 0.7, `top_p` 0.8 and `chat_template_kwargs.enable_thinking` set to the same
  per-case flag as `smoke.py`'s `think` (`math` on, the others off); both GGUF chat templates
  reference `enable_thinking`. The vision case sends the loose test image as a
  `data:image/png;base64,` URL. A case whose image or projector is missing is recorded as
  `{"name", "skipped": reason}`; a request that fails is recorded as `{"name", "error": message}`
  and the run goes on to the next case.
- **Numbers come from the running server.** Token counts and rates are `llama-server`'s own
  `timings` (falling back to `usage`), wall time is measured around the request, resident size
  is `ps -o rss=` of the server process after each case, and `reasoning_chars` records the
  length of `reasoning_content`. One JSONL row per case is appended to
  `build/evidence/text-generation/llama-smoke-<model>-<UTC stamp>.rows.jsonl` as it completes;
  the summary `llama-smoke-<model>-<UTC stamp>.json` and the server log of the same name are
  written beside it, so a later run starts a new stamp instead of overwriting evidence. The
  summary holds the rows and `peak_rss_bytes` (the highest post-case reading), the model's
  pinned revision and licence, the server's `--version` line, the sha256 of the image sent, the
  exact command and the start time. `exit` is null when the script stopped the server itself
  and the child's exit code when the child ended first.
- **The watchdog is the host's rule, shared.** The stop-line rule (`swap-unreadable`, `swap` at
  or above `SWAP_STOP_MIB` (32 GiB), `pressure` at level 2 or more) becomes
  `host.memory_stop_reason(used, level)`, called by both `video_eval` and `llama_smoke`. A
  thread samples `host.swap_used_mib()` and `host.pressure_level()` every 5 s from before load
  until the server stops and stops the server's process group, recording `kill_reason`
  (`swap-unreadable`, `swap`, `pressure`, or `load-timeout` after 1800 s without readiness).
  The kill helper `stop_group`, already written and tested for the video evaluation, moves from
  `video_generation/scripts/process_group.py` into `local_models.core.host`; `video_eval`
  imports it from there. One copy of each rule, and measurement scripts still import only the
  four shared core modules.
- **Statuses.** The script exits non-zero when the server never became ready (naming the
  `kill_reason` or exit status) or when every case failed (naming a `kill_reason` if one
  fired); the rows and the JSON report are written in both cases before exiting.

## Risks / Trade-offs

- [The script's numbers differ from the Ollama script's even with the same prompts: different
  quantization and engine] -> the evidence records the command and precision; the two are not
  compared as the same setting.
- [A future llama.cpp renames a flag or a `timings` field] -> the script relies on `-m`, `-c`,
  `-ngl`, `--host`, `--port`, `--jinja`, `--no-webui`, `--mmproj`, `/health`, `/props`
  `model_path` and `/v1/chat/completions`; a missing `timings` falls back to `usage` and prints
  `?` for rates. A `/props` that stops naming the model leaves the load loop waiting until
  `load-timeout`.
- [Tests spawn Python subprocesses that open a local port] -> the fake server and wrapper live
  under the test's `tmp_path`, the port is the kernel-assigned one, swap and pressure readings
  are stubbed, and each run stops its child; no model or weight file is read.

## Migration Plan

Code and tests only; revert the commit to undo. `stop_group` keeps its name, signature and
behaviour, so `video_eval` and its tests need only the import change.
