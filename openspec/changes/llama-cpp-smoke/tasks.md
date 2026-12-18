## 1. Script and shared helper

- [x] 1.1 Move `stop_group` from `video_generation/scripts/process_group.py` and the
      swap/pressure stop rule from `video_eval.py` into `local_models.core.host` as `stop_group`
      and `memory_stop_reason`, remove `process_group.py`, and import both from there in
      `video_eval.py`; done when the video evaluation's tests pass unchanged.
- [x] 1.2 Write `text_generation/scripts/llama_smoke.py` and declare `llama-smoke` as a heavy
      script in `text_generation/__init__.py`; done when `local-models eval text-generation`
      lists `llama-smoke` as running this python under a ticket, the script parses as Python
      3.11 with only the shared core imports, waits for `/health` and `/props` to name the
      package, appends one JSONL row per case to stamped evidence files, and turns SIGTERM and
      SIGHUP into a stop of the server group.

## 2. Tests and page

- [x] 2.1 Add `tests/capabilities/text_generation/test_llama_smoke.py`: file picking, server
      command, the chat request against a local fake HTTP server, a whole run against a fake
      `llama-server` wrapper, skipped and failed cases recorded as rows, a foreign server on the
      port refused, and the watchdog stopping it at swap, pressure or unreadable swap; done when
      the tests pass without a model and leave no server running.
- [x] 2.2 Name `llama-smoke` in the "Run it" section of `docs/reference/capabilities/text-generation.md`;
      done when the page says it starts `llama-server` on a catalog model and needs a ticket.

## 3. Checks

- [x] 3.1 Run `mise run check` on the change; done when it exits 0.
