## Why

`docs/reference/consumers.md` contradicts `catalog/consumers.toml` and the catalog spec. It says
only four projects need a generative model at product run time, while the catalog declares six
consumers that run one today (hindsight, symphron, opencode, filmkit, semble, rethinking-work), and
it names only three of them. It restates model choices and measured numbers that belong to the
catalog and the capability pages, says "five layers" in a paragraph that then says "four", names a
film repository that is not on disk, reports symphron's judgments as resting on the agent's own call
after its own row says the sidecar is connected, and calls music and video generation unchosen
after the catalog chose models for both.

## What Changes

- `docs/reference/consumers.md` lists the declared consumers with the capability keys each uses,
  lists the other canonical repositories under `~/projects` that carry an `.ethos/` directory by
  the capabilities they would use or need, and cites capability pages instead of restating models
  and numbers.
- A test checks the consumers page's table against `catalog/consumers.toml`, that the capability
  pages are exactly the chosen capabilities, and that every capability key the page names is
  declared in the catalog.
- `docs/README.md` and `docs/reference/README.md` describe the page by what it now holds.

## Capabilities

### New Capabilities

None: reference pages and their test; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/reference/consumers.md`
- `docs/README.md`
- `docs/reference/README.md`
- `tests/core/test_reference_pages.py`
