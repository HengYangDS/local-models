---
subject: local-models:decision:capability-layout
role: decision
state: canonical
decision_id: DR-0001
decision_status: accepted
date: 2026-12-16
relations: {}
---

# DR-0001: The Capability Is the Repository's One Organizing Axis

Purpose: preserve why this repository is laid out by model capability, in English, with one
catalog for current state, and what that rules out.

## Context

Until 2026-12-16 the repository grew by date and by modality: measurement scripts under
`bench/<modality>/`, each with its own interpreter path and helpers; current conclusions in
three Chinese pages; dated records beside them; and a weights record in Markdown with a shell
loop to check it. The same fact (which model a consumer runs, which interpreter a script needs)
was written in several places and drifted: on 2026-12-12 the coverage page said one embedding
default while the largest consumer ran another. The owner asked for one repository for every
local-model topic, governed by ETHOS, organised semantically, with deep modules and a small
surface, and set the Python range to `>=3.14,<3.15`. A committee of four reviewers proposed
the end state over two rounds.

## Decision

The owner chose on 2026-12-16 to organise by capability (「1 By capability」), in English
throughout (「本仓库可以纯英文」).

- A capability is named for its effect for the caller (`speech-recognition`,
  `instruction-extraction`), with the Hugging Face task name where one fits. It is the only
  directory axis below each role: `src/local_models/capabilities/<capability>/`,
  `docs/reference/capabilities/<capability>.md`, `docs/research/capabilities/<capability>/`.
  Amended 2026-12-28: research is grouped by axis; see [DR-0002](dr-0002-research-axes.md).
- Current state is declared once, in `catalog/` (capabilities, models, runtimes, consumers,
  weight records), and read by the repository's command; pages explain it and do not
  restate it.
- Each capability declares its evaluations; the command's `eval` verb is the one way to run them, in
  the interpreter its runtime declares, and refuses heavy ones outside a host ticket.
- Measurement scripts stay as they ran and are checked statically; they are rewritten only
  when a capability is measured again.
- Documents live in ETHOS's role homes and carry front matter; Chinese stays only where it is
  data or the owner's quoted words.
- Amended 2026-12-17: the owner directed the agent to decide independently and fix what
  should be fixed from a whole-repository view, at the essence (「你自行做最佳决策，要求应修尽修，
  全局视角，上位本质优化，追求理想终态」). The script-freeze rule is amended for repairs only: a
  script may be changed to remove a defect that leaves how it computes its numbers unchanged,
  or to repair parsing or path handling when the recorded run's raw rows prove every recorded
  number unchanged; changing a measurement's method still happens only when the capability is
  measured again. The OpenSpec Change harden-evaluations carries the repairs and their tests:
  shared host readings and pinned snapshots, guarded sibling report paths, the Chinese denial
  parser, recorded picture token counts, per-run replay ledgers, one-pass page substitution,
  argument parsing, empty-input guards, and duplicate imports.

## Alternatives Rejected

- By modality (`audio/`, `text/`, `vision/`): speech recognition, OCR and multimodal embedding
  sit on its borders, and the old layout had already split one job across two directories.
- By consumer: one model's facts would be repeated in every consumer that uses it.
- By runtime: the layout would move with every runtime upgrade, while a capability changes only
  when the need changes.
- Keeping the documents in Chinese with English code: two languages for one reader, and
  translation at every boundary between code and prose.

## Consequences and Boundary

- A new capability is a catalog entry, a package with its evaluations, and a reference page; a
  new measurement is a dated research page under that capability.
- Pages may no longer carry a current fact that the catalog holds; the command's `doctor` verb
  compares the catalog with the host.
- Dated records keep the content of their day; their Chinese originals remain in Git history.
- The absorption of the earlier local evaluation repository and the rebuild of the ACE-Step and ltx-2-mlx
  environments are separate Changes.

## Evidence and Revisit

The design, its alternatives and its checks are the OpenSpec Change `capability-layout`, archived
at `openspec/changes/archive/2026-12-17-capability-layout/`. Revisit if a capability cannot be
named for its effect without naming its consumer, or if two capabilities keep sharing one
evaluation.
