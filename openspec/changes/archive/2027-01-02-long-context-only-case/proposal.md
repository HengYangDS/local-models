# Run one named llama-long-context case

## Why

The 2027-01-02 run of `llama-long-context` on `nemotron-3.5-super-vl-120b-a12b-q4-0` found the
five single needles and was stopped on memory pressure while serving the ten-needle case
`multi-10`. The script has no way to run that case alone.

## What Changes

- `llama_longctx.py` takes `--only NAME`, refuses a name that is not a case, and records the
  chosen name in the report.
- A test covers `--only` and the refusal of an unknown name.

## Capabilities

### New Capabilities

None: an evaluation option; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/capabilities/text_generation/scripts/llama_longctx.py`
- `tests/capabilities/text_generation/test_llama_longctx.py`
- `CHANGELOG.md`
