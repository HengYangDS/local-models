## 1. Reconcile the page

- [x] 1.1 Rewrite `docs/reference/consumers.md` against `catalog/consumers.toml` and the
      capability pages; done when all declared consumers, their capability keys and the remaining
      repositories agree with the catalog, and no model choice or measured number is restated.
- [x] 1.2 Update the `reference/consumers.md` rows of `docs/README.md` and
      `docs/reference/README.md`; done when the descriptions match the page.

## 2. Guard

- [x] 2.1 Add `tests/core/test_reference_pages.py`; done when it checks the consumers table and
      the capability keys the page names against the catalog, the capability pages are exactly
      the chosen capabilities, and each fails on a disagreement.

## 3. Checks

- [x] 3.1 Have the change read by an independent reader; done when every finding is answered.
- [x] 3.2 Run `mise run check`; done when it exits 0.
