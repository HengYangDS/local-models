## 1. Survey record

- [x] 1.1 Rewrite `docs/research/workstation/2026-12-18-local-model-survey-at-96gb.md` around the
      2026-12-18 sweep: method and its limits, memory model, scenario map over all 33 catalog
      capabilities, 2026 candidates per scenario, the retirement rule and retired 2025 models,
      the two tier packages on disk, what to measure next, unproved; done when Prettier passes
      and every host figure cites the page it comes from.
- [x] 1.2 Update the 12-18 status in `docs/plans/2026-12-14-local-models-roadmap.md` to name the
      2026 tier packages and measurement order; done when the roadmap links the survey page and
      names no retired model as next.
- [x] 1.3 Update the capability index pointer in `docs/reference/capabilities/README.md`; done
      when it names the 2026 survey coverage.

## 2. Catalog

- [x] 2.1 Add `catalog/weights/qwen4-35b-a3b-q8.tsv` and
      `catalog/weights/nemotron-3.5-super-vl-120b-a12b-q4-0.tsv` from the downloaded files; done
      when each line matches the file's size and SHA-256.
- [x] 2.2 Add both models and the `llama-cpp` runtime to `catalog/models.toml` and
      `catalog/runtimes.toml`; done when `local-models verify <package>` passes for both and
      `local-models doctor` reports no finding for `llama-cpp`.

## 3. Checks

- [x] 3.1 Run `mise run check` on the change; done when it exits 0.
