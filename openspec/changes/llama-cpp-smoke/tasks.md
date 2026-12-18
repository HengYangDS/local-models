## 1. Script and shared helper

- [x] 1.1 Move `stop_group` from `video_generation/scripts/process_group.py` to
      `local_models.core.host`, remove `process_group.py`, and import it from there in
      `video_eval.py`; done when the video evaluation's `stop_group` tests pass unchanged.
- [x] 1.2 Write `text_generation/scripts/llama_smoke.py` and declare `llama-smoke` as a heavy
      script in `text_generation/__init__.py`; done when `local-models eval text-generation`
      lists `llama-smoke` as running this python under a ticket and the script parses as
      Python 3.11 with only the shared core imports.

## 2. Tests and page

- [x] 2.1 Add `tests/capabilities/text_generation/test_llama_smoke.py`: file picking, server
      command, the chat request against a local fake HTTP server, a whole run against a fake
      `llama-server` wrapper, and the watchdog stopping it at swap over the limit; done when
      the tests pass without a model.
- [x] 2.2 Name `llama-smoke` in the "Run it" section of `docs/reference/capabilities/text-generation.md`;
      done when the page says it starts `llama-server` on a catalog model and needs a ticket.

## 3. Checks

- [x] 3.1 Run `mise run check` on the change; done when it exits 0.
