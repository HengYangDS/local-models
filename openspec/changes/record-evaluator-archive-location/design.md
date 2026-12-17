# Design

## Context

On 2026-12-17 the owner directed the deletion of `~/projects/local-ai-evals` after its content
was absorbed (`absorb-local-ai-evals`). The repository was archived at
`~/projects/handoffs/2026-12-17-local-ai-evals/` (full Git bundle `local-ai-evals.bundle` and
`evidence.tar.gz`) and then moved to the Trash. A scan of the tracked documents found one page
that states the evaluator still lives at the removed path:
`docs/research/text-embedding/2026-10-12-embedding-shortlist.md`, in its opening paragraph and in
the `/v1/embeddings` contract fixture paragraph. Every other mention is provenance or history
and stays true.

## Goals / Non-Goals

Goals:

- The page reads true after the deletion: it names the archive location once and uses past tense.
- The rest of the page's content and its numbers stay unchanged.

Non-Goals:

- Rewriting other research pages or the CHANGELOG's absorption record.
- Adding the archive location to the catalog or to any host configuration.

## Decisions

- **D1 — The page names the archive directory once, in the opening paragraph.** Later sentences
  refer to the archived repository, so there is one place to keep current.
- **D2 — No spec delta.** OpenSpec's native option for a documentation wording change is
  `skip_specs: true` in the Change's `.openspec.yaml`; no requirement or capability changes.

## Risks / Trade-offs

- The archive directory lives under `~/projects/handoffs/`; if that tree moves or its retention
  ends, the pointer becomes stale. The archive's own `README.md` records the same path, the
  checksums and the restore steps.

## Migration Plan

Edit the page and the CHANGELOG entry on the Change's lane, then archive and land through the
usual ETHOS lifecycle.

## Open Questions

None.
