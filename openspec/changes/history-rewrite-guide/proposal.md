# Record how this repository's history is rewritten

## Why

DR-0005 made work records local-only, and the copies already in Git history were then deleted by
rewriting the history, re-signing every commit and tag, and recreating the GitHub repository.
The steps and the places ETHOS refuses or must be preserved were learned the hard way and
exist today only in that session and in a keeper's memory, not in the repository.

## What Changes

- A guide in `docs/guides/rewriting-history.md` records when and how to remove tracked paths
  from the whole history of this repository and afterwards confirm the result.
- The guides index links it and `CHANGELOG.md` records it under `[Unreleased]`.

## Capabilities

### New Capabilities

None: a maintenance guide; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/guides/rewriting-history.md`, new
- `docs/guides/README.md`
- `CHANGELOG.md`
