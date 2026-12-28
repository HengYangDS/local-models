# Remove date prefixes and host-private references

## Why

The owner found that tracked files still start with a date prefix and that the repository does
not read as a productized public repository. Dates belong in a page's title and text, not in its
file name; host-private paths and private-repository names do not belong in a public repository.

## What Changes

- **BREAKING** Rename every tracked Markdown file whose name starts with a date (measurement
  records, retrospectives, plans, shortlists) to a name without the date prefix; the date stays in
  the page title and text. Links, frontmatter subjects and indexes follow.
- Replace host-private paths and private-repository names in tracked docs and catalog comments
  with neutral wording; keep machine paths that the catalog needs as `~` paths.
- Record the naming rule in a decision record and the changelog.

## Capabilities

### New Capabilities

None: documentation and naming; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/**` (renamed files and rewritten links)
- `docs/decisions/` (new decision record)
- `AGENTS.md`, `README.md`, `CHANGELOG.md`
- `catalog/` comments where private paths appear
