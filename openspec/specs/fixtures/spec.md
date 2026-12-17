# fixtures Specification

## Purpose

The shared inputs under `fixtures/`: how an evaluation reads one by name, and how the suite checks that a stored sample matches the digest recorded beside it.

## Requirements

### Requirement: A shared fixture is read by name

An evaluation SHALL read a shared fixture by the fixture's path below `fixtures/` without its
`.json` suffix, so that a fixture in a subdirectory is named the same way as one at the top. A
fixture JSON that records an `audio_sha256` SHALL sit beside the single `.wav` file whose digest
that field records.

#### Scenario: An evaluation reads a fixture in a subdirectory

- **WHEN** an evaluation reads the fixture named `asr/reference`
- **THEN** it gets the JSON of `fixtures/asr/reference.json`, whose `audio_sha256` equals the
  digest of the `jfk.wav` stored in the same directory

### Requirement: A stored sample matches its recorded digest

The test suite SHALL recompute the SHA-256 of the `.wav` file stored beside every fixture JSON
that records an `audio_sha256` and SHALL fail, naming the sample and both digests, when the
recomputed value differs from the recorded one, without loading a model.

#### Scenario: A stored sample differs from its record

- **WHEN** the stored `.wav` differs from the digest its fixture JSON records
- **THEN** the suite fails naming the sample, the recorded digest and the observed digest

#### Scenario: The stored samples match their records

- **WHEN** the suite runs against the committed fixtures
- **THEN** each recorded `audio_sha256` equals the digest of the `.wav` file beside it
