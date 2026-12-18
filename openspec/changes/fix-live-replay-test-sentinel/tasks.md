## 1. Test

- [x] 1.1 In `tests/capabilities/instruction_extraction/test_live_replay.py`, replace the fake
      old command `"old"` and its assertion with `stale-judge`; done when the test
      passes and a run whose interpreter path contains `old` (for example a temp venv under
      `/var/folders/`) also passes.

## 2. Checks

- [x] 2.1 Run `mise run check` on the change; done when it exits 0.
