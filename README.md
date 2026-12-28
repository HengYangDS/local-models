# local-models

`local-models` declares which local model does each job on one workstation, how good the
evidence is, and who runs it. The repository holds the declared facts, the command that checks
them against the host and runs the evaluations, the evaluations themselves, and the reference,
guides and research that record how each conclusion was reached.

## Where to read

- [The documentation](docs/README.md): the reference page of each capability and the consumers,
  the guides, the governance, the decisions and the research.
- [The specifications](openspec/specs/): what the catalog, the evaluations, the fixtures, the
  host check and the publication guarantee.
- [The Changelog](CHANGELOG.md): what each release changes.
- [CONTRIBUTING.md](CONTRIBUTING.md): how to set up a checkout and run the checks.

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

## Licence

[MIT](LICENSE)
