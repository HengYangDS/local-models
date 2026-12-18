## 1. Fix

- [x] 1.1 Add `signal_group` to `src/local_models/core/host.py` and use it in `stop_group`, with
      a test in `tests/core/test_host.py` that stops a group whose leader has already exited;
      done when the test passes and the video and llama-smoke stop tests still pass.
- [x] 1.2 Check a units digit of 1 and accept a `ValueError` guard in
      `src/local_models/capabilities/text_generation/scripts/answer_rubric.py`, update the
      docstring of `src/local_models/capabilities/text_generation/scripts/llama_reasoning.py` and
      the cases in `tests/capabilities/text_generation/test_deeper_measurements.py`; done when
      the rubric tests pass.

## 2. Checks

- [x] 2.1 Run `mise run check` on the change; done when it exits 0.
