## 1. Survey record

- [x] 1.1 Write `docs/research/workstation/2026-12-18-local-model-survey-at-96gb.md` with the scope
      change, memory arithmetic, scenario map and candidate tables at most 96 GB; done when
      Prettier passes on it and every number measured on this host cites the page it comes from.
- [x] 1.2 List the page in `docs/research/workstation/README.md`; done when the link resolves.
- [x] 1.3 Add a dated status to `docs/plans/2026-12-14-local-models-roadmap.md` naming the page
      and the next candidates; done when the roadmap links the page.

## 2. Catalog

- [x] 2.1 Add the surveyed scenarios found without a catalog entry as `omitted` with their
      reasons in `catalog/capabilities.toml`; done when the catalog tests pass and every new
      entry has a reason.
- [x] 2.2 Update the omitted list in `docs/reference/capabilities/README.md` to name the new
      entries; done when it matches the catalog's `omitted` entries.

## 3. Checks

- [x] 3.1 Run `mise run check` on the change; done when it exits 0.
