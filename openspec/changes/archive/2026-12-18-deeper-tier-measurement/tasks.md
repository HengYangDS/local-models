## 1. Shared harness and scripts

- [x] 1.1 Factor `resolve(name)` and `serving(target, ctx, port, log_path)` out of
      `llama_smoke.py` and add `max_tokens`, `temperature`, `top_p` and `template` keyword options
      to `ask`; done when `llama_smoke.main` keeps its record and messages and
      `tests/capabilities/text_generation/test_llama_smoke.py` passes unchanged.
- [x] 1.2 Write `llama_longctx.py` and declare `llama-long-context` as a heavy script in
      `text_generation/__init__.py`; done when it starts `llama-server` at `--ctx` plus the probe's 32,768, asks the five
      edge needles and the ten-needle question built from the shared filler, appends one row per
      case to stamped evidence files and stops the server on the watchdog line.
- [x] 1.3 Write `llama_reasoning.py` and declare `llama-reasoning` as a heavy script; done when
      it asks the smoke's math question at each `reasoning_effort` level with
      `chat_template_kwargs` carrying only that level and writes the row with the full reasoning
      and answer text and the math score.
- [x] 1.4 Write `answer_rubric.py` and `answer_score.py` and declare `answer-score` as a heavy
      script; done when one invocation runs an `ollama:` and a `llama:` target in order, unloads
      the Ollama model before starting `llama-server`, saves full answers, scores the four cases
      and writes the stamped summary and rows.

## 2. Tests and page

- [x] 2.1 Add `tests/capabilities/text_generation/test_deeper_measurements.py`: rubric checks
      with positive and negative answers (including the `3、9、7、1` cycle and a wrong `chunk`),
      needle prompt construction, target parsing, and one fake-server run of each new script;
      done when the tests pass without a model and leave no server running.
- [x] 2.2 Name the three evaluations in the "Run it" section of
      `docs/reference/capabilities/text-generation.md`; done when the page says what each starts
      and that it needs a ticket.

## 3. Checks

- [x] 3.1 Run `mise run check` on the change; done when it exits 0.
