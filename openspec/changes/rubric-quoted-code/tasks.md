## 1. Fix

- [x] 1.1 Read the claim that names the exponent 100 in the math check of
      `src/local_models/capabilities/text_generation/scripts/answer_rubric.py`, with cases in
      `tests/capabilities/text_generation/test_answer_rubric.py`; done when the cases pass.
- [x] 1.2 Remove Markdown quote markers before code extraction in
      `src/local_models/capabilities/text_generation/scripts/answer_rubric.py`, with a quoted
      function and a doctest case in `tests/capabilities/text_generation/test_answer_rubric.py`;
      done when the cases pass.

## 2. Checks

- [x] 2.1 Run `mise run check` on the change; done when it exits 0.
- [ ] 2.2 Have the change reviewed by a reviewer that has not seen it; done when each finding
      is answered in code or in the design.
