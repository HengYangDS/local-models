## 1. Fix

- [x] 1.1 Send `enable_thinking` with each level in
      `src/local_models/capabilities/text_generation/scripts/llama_reasoning.py`, with the pair
      checked in `tests/capabilities/text_generation/test_llama_reasoning.py`; done when the
      test passes.

## 2. Checks

- [x] 2.1 Run `mise run check` on the change; done when it exits 0.
- [x] 2.2 Have the change reviewed by a reviewer that has not seen it; done when each finding
      is answered in code or in the design.
