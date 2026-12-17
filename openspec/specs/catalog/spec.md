# catalog Specification

## Purpose

The declared current state of local model use on this host: which capability uses which model, how each model and runtime is reached, who pins what, and the identity of the weights this repository downloads. Everything else reads these facts from here.

## Requirements

### Requirement: Each fact of the current state has one declared place

The repository SHALL hold the current state of local model use as declared entries under `catalog/`:
capabilities, models, runtimes, consumers and the per-file identity of downloaded weights. Documents
SHALL cite catalog keys for these facts and SHALL NOT restate a model choice, a version or a pin.

#### Scenario: A chosen model changes

- **WHEN** the model chosen for a capability changes
- **THEN** one entry in `catalog/capabilities.toml` changes, and no document needs an edit to stay true

### Requirement: Catalog entries are validated when loaded

Loading the catalog SHALL refuse an entry that names an undeclared capability, model, runtime or
consumer, or that is missing a required field, and SHALL name the file, the key and the field.

#### Scenario: A model names an undeclared runtime

- **WHEN** `catalog/models.toml` gives a model a runtime that `catalog/runtimes.toml` does not declare
- **THEN** loading fails with the model's key and the unknown runtime, and no command proceeds

### Requirement: A consumer entry points at its pin instead of copying it

A consumer entry SHALL record the file and key where that consumer pins a model, and who may load or
unload the runtime it shares. It SHALL NOT hold the pinned value itself.

#### Scenario: A consumer upgrades its pin

- **WHEN** a consumer changes the model named at its pin
- **THEN** the catalog needs no edit, and `doctor` reports whether the new value equals the capability's chosen model

### Requirement: Capabilities left out are declared with a reason

The catalog SHALL list each capability this host deliberately does without, with the reason, so that
a missing capability is distinguishable from one never considered.

#### Scenario: Someone asks for an omitted capability

- **WHEN** a reader looks up a capability that the host does without
- **THEN** its catalog entry states that it is omitted and why
