---
subject: local-models:guide:weights
role: how-to
state: canonical
relations:
  derives_from: ../../catalog/models.toml
---

# Weights this repository downloads

Most models on this host are stored by their runtime: Ollama's store and the Hugging Face cache,
recorded in `~/projects/agentic-workstation-notes/models.md`. Six packages were downloaded by
this repository itself, under `build/runtime/models/` (ignored by Git): the two image packages
in `image/`, and the video and music packages in `video/` and `music/`. Each is pinned to a
revision and recorded file by file, so a changed or truncated file is found before it is used.
The two records cover different directories, and each is the only record of its part.

## Where the record lives

- `catalog/models.toml`: each model's source, revision and licence; a model this repository
  downloaded names its record with `weights = "<package>"`.
- `catalog/weights/<package>.tsv`: one line per file, tab-separated: the path relative to
  `build/`, the size in bytes and the SHA-256.

Each file under `catalog/weights/` is one package; its name is the package name that `verify`
takes.

## Verify

```bash
local-models verify <package>
```

It recomputes the size and SHA-256 of every recorded file and prints one line for each file
that is missing or differs, then `<package>: matches` or `<package>: differs`; it exits 1 when
anything differs. It reads only the files the record lists, so a file added to a package is not
reported. On 2026-12-17 all six packages matched, in 72 seconds of reading at nice 15
(`build/evidence/weights/verify-20261217-0535.log`). The weights were also verified in full on
2026-12-12. After the video and music packages moved to `build/runtime/models/` on 2026-12-17,
the four moved packages matched again (`build/evidence/weights/verify-20261217-move.log`).

## Download or replace

- Pin the revision: `hf download <repository> --revision <commit> --local-dir <directory>`.
- In the same commit, update the model's `revision` in `catalog/models.toml` and regenerate the
  package's record, then run `local-models verify <package>`.
- A file that is missing or differs: stop using the package. `missing` is a lost file; a
  changed size or hash is truncation or a different file. Fetch it again at the pinned
  revision.
- The two image packages were downloaded by mflux's `--local-dir`, not as Hugging Face
  snapshots; the second line of each `.cache/huggingface/download/*.metadata` is the upstream
  etag, which confirms that a local file is still the one downloaded.

## What the records cannot show

- How each package compared with its upstream manifest at download time, recorded on
  2026-12-12: LTX-2.3, 7 large files matched the manifest's SHA-256 and 7 small files have no
  upstream hash; Gemma 3, 4 and 10; LTX-2.5, 15 and 12, with two download receipts
  (`build/runtime/models/video/ltx25-fetch-done.json`, `ltx25-dev-done.json`); the two
  image packages, every file matched its download etag.
- ACE-Step: the record holds the 26 files on disk. `.gitattributes` and `README.md` are in
  the upstream manifest but were not downloaded. Two files,
  `acestep-v15-turbo/configuration_acestep_v15.py` (212 bytes) and
  `modeling_acestep_v15_turbo.py` (108,712 bytes), were written by the installed ACE-Step
  package and differ from the upstream revision (13,130 and 96,036 bytes); downloading the
  package again will report them as changed.
