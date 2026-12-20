## 1. Sidecar

- [x] 1.1 In `judge.py`, change `KEEP_ALIVE` to `"15m"` and rewrite its comment to the current
      rule: every declared caller sends the same value, which the catalog declares; done when the
      judge tests pass and no comment there still says the sidecar sends 30 minutes.

## 2. Catalog and doctor

- [x] 2.1 In `catalog/runtimes.toml [ollama]`, declare `keep_alive = "15m"`; in `catalog.py`, read
      it into `Runtime.keep_alive` and reject it on a runtime not marked `shared`; done when a
      catalog test shows the rejection and the value loads.
- [x] 2.2 In `doctor.consumers`, compare each declared caller's keep-alive with the declared value
      and report a deviating caller or an empty declaration, keeping the different-values check
      for settings without a declared value; done when `tests/core/test_doctor.py` covers a match,
      a deviating caller and no declared caller.

## 3. Specification and documentation

- [x] 3.1 Update the `host-check` requirement and its scenarios in the Change's host-check spec;
      done when `openspec validate unified-keep-alive --strict` passes.
- [x] 3.2 Update `docs/guides/running-on-this-host.md`,
      `docs/reference/capabilities/instruction-extraction.md` and the `catalog/consumers.toml`
      header comment; done when none says the keep-alive values differ.

## 4. Outside the repository

- [x] 4.1 Ask the tool supply-chain session to set the five Hindsight plist `keep_alive` keys to
      15m and restart the Hindsight API; done when that session reports it done and `doctor`
      reports no keep-alive finding (the plist holds five 15m values and the API reloaded at
      14:00 CST, 2026-12-20).

## 5. Checks

- [x] 5.1 Run `mise run check`, have the change read by an independent reader and answer the
      findings; done when check exits 0 and every finding is answered.
