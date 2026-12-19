## 1. Change

- [x] 1.1 Size the prompts of
      `src/local_models/capabilities/text_generation/scripts/llama_longctx.py` from the server's
      `/tokenize`, with the fake server's `/tokenize` in
      `tests/capabilities/text_generation/conftest.py` and cases in
      `tests/capabilities/text_generation/test_llama_longctx.py`; done when the tests pass.
- [x] 1.2 Ask `src/local_models/capabilities/text_generation/scripts/llama_reasoning.py` at the
      levels of the switch whose levels `/apply-template` renders distinctly, with cases in
      `tests/capabilities/text_generation/test_llama_reasoning.py` and the "Run it" text of
      `docs/reference/capabilities/text-generation.md`; done when the tests pass.

## 2. Checks

- [ ] 2.1 Run `mise run check` on the change; done when it exits 0.
- [x] 2.2 Have the change reviewed by a reviewer that has not seen it; done when each finding
      is answered in code or in the design.
