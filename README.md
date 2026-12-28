# local-models

Local models on this host: which model does each job, how good the evidence is, and who runs
it. The repository holds the declared facts, the command that checks them against the host and
runs the evaluations, the evaluations themselves, and the record of how each conclusion was
reached.

## Layout

- `catalog/`: the current state, declared once. Capabilities with their chosen models, the
  models with their source, revision and licence, the runtimes that reach them, the consumers
  that pin them, and the per-file records of the weights this repository downloaded.
- `src/local_models/`: the `local-models` command. `core/` reads the catalog and checks the
  host; `capabilities/<capability>/` declares each capability's evaluations, with its
  measurement scripts in `scripts/`.
- `fixtures/`: evaluation corpora shared by several capabilities.
- `docs/`: the explanation and the record, organised by role and then by capability; start at
  [docs/README.md](docs/README.md).
- `build/`: weights, evaluation output and other generated files; ignored by Git.

## The command

```bash
local-models doctor
local-models verify <package>
local-models eval [<capability> [<evaluation> [its options]]]
```

- `doctor` compares the catalog with this host: runtimes and their versions, the models each
  consumer pins, the files consumers run from this repository, and the settings callers send to a
  shared runtime; `doctor --deep` also recomputes the weight records.
- `verify` recomputes the size and SHA-256 of every recorded file of a weights package.
- `eval` with no names lists every evaluation, where it runs and whether it needs a host
  ticket; with names it runs one. Heavy evaluations refuse to start outside a ticket and print
  the command that queues one.

None of these loads a model except an evaluation you run. Before running one, read
[Running on this host](docs/guides/running-on-this-host.md).

## Origin

Moved from an earlier benchmark repository on 2026-12-12, with the SHA-256 of all 52 scripts and documents
unchanged by the move. Reorganised by capability, in English, on 2026-12-16 and 2026-12-17
([DR-0001](docs/decisions/dr-0001-capability-layout.md)); the earlier Chinese documents are in
Git history.

## Licence

[MIT](LICENSE)
