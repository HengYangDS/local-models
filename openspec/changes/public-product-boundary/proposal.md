# Public product boundary

## Why

The owner said a daily retrospective kept in a tracked file does not fit a repository that is a
public product, that a date moved to the middle of a file name is still a date in the name, and
that the repository's position should be read from what a public product offers. The other
repositories this host governs track no daily work records. The tracked tree still held 14 daily
retrospectives named `retrospective-YYYY-MM-DD.md`, internal working plans under `docs/plans/`,
two superseded snapshots, private repository names, and a publication role that said the
repository is private while it is public.

## What Changes

- **BREAKING** The 14 daily retrospectives, `docs/plans/` (roadmap and OCR closeout plan) and
  the superseded snapshots `coverage-snapshot.md` and `deployment-practice.md` are removed from
  the tracked tree; a local copy stays in ignored evidence under `build/evidence/`, and Git
  history keeps the tracked copies.
- **BREAKING** No tracked file name carries a date anywhere. Daily work records, working plans
  and superseded snapshots are not tracked at all; the rule is recorded in a new decision record.
- The private repository names `dmgr`, `web-ingestion-benchmark` and
  `data-department-recruitment` become neutral wording in the consumers reference and the
  data-department survey.
- The publication peer declares the role `public_distribution`; the publication specification
  states the public case beside the private one.
- README, `docs/README.md`, `docs/research/README.md`, the workstation index, `AGENTS.md`, the
  capability pages that cited the removed pages and `CHANGELOG.md` state the product position
  and link only tracked pages.

## Capabilities

### New Capabilities

None: documentation boundary and decision records; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

The publication specification gains the requirement that a public GitHub peer declares
`public_distribution`.

## Impact

- `docs/research/workstation/` (retrospectives and snapshots removed; index rewritten)
- `docs/plans/` (removed)
- `docs/README.md`, `docs/research/README.md`, `docs/reference/capabilities/README.md`,
  `docs/reference/capabilities/code-retrieval.md`,
  `docs/reference/capabilities/document-ocr.md`,
  `docs/reference/capabilities/text-classification.md`,
  `docs/reference/consumers.md`,
  `docs/research/capabilities/text-generation/dory2-4b-cap-2048.md`,
  `docs/research/workstation/local-model-survey.md`,
  `docs/research/workstation/local-model-survey-at-96gb.md`,
  `docs/research/scenarios/data-department/survey.md`
- `docs/decisions/dr-0002-research-axes.md`, `docs/decisions/dr-0004-file-names-carry-no-date.md`,
  `docs/decisions/dr-0005-public-product-boundary.md` (new), `docs/decisions/README.md`
- `README.md`, `AGENTS.md`, `CHANGELOG.md`
- `.ethos/release.toml`, `openspec/specs/publication/spec.md`
- `openspec/changes/public-product-boundary/`
