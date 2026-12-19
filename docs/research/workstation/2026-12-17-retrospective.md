---
subject: local-models:research:workstation:2026-12-17-retrospective
role: history
state: canonical
relations: {}
---

# Retrospective of 2026-12-17: local-models

This page was written on 2026-12-17 at about 20:30 and kept as a local draft. It is recorded on
2026-12-19 with the [retrospective of that day](2026-12-19-retrospective.md), which says what
became of its risks. Besides formatting and the `role` in its front matter, the only edits are an
English rendering beside the owner's quoted words and the 12-16 root causes named by the English
headings of [that page](2026-12-16-retrospective.md).

## Outcome against the owner's goal

The day's goal was to make `local-models` the one ETHOS-governed repository for local models on this host, with the terminal-state structure and local-ai-evals absorbed.

Done and verified:

- Five Changes archived on `dev` and published: `capability-layout` (b158f08), `declare-github-publication` (8588477), `absorb-local-ai-evals` (9d026d0), `harden-evaluations` (80eba94), `record-evaluator-archive-location` (e8e8520). Remote `refs/heads/dev` = `e8e8520` (read with `git ls-remote`).
- Both lane worktrees retired through `ethos lane retire` with the content-review receipt; `refs/heads/work/` is empty and the worktrees directory is empty.
- Main checkout clean at `e8e8520`.
- Whole-repo review completed (ponytail audit and open-code-review scan) at `e8e8520`; findings in `build/runtime/work/ocr/review-2026-12-17.md` (local, ignored).

Not done: the fixes the review found, and all the consumer-side items from 12-16.

## What worked

- The ETHOS full lifecycle per Change (prewrite, readiness, full proof under a host ticket, land, closeout, publish) gave each Change a reproducible verdict; the archived-head proof and closeout left no drift between main and the lane.
- The independent review before archive caught real defects twice: `harden-evaluations` answers at b4a5093, `absorb-local-ai-evals` answers at c7dfec0 and 142a7e1.
- Lane retirement refused to proceed until a content review receipt existed, which forced the nontracked content to be looked at before disposal.

## Decisions taken under delegation

The owner said 「你自行做最佳决策，要求应修尽修，全局视角，上位本质优化，追求理想终态」 ("decide what is best yourself; fix everything that should be fixed; take the global view; optimise at the level of the essence; pursue the ideal terminal state").

- Split the hardening into its own Change (`harden-evaluations`) instead of folding it into `absorb-local-ai-evals`, so each Change had one scope and one proof.
- Recorded the evaluator archive location as a docs-only Change (`skip_specs: true`) after the structure settled.
- Retired the two landed lanes, published `dev`, and chose to keep the review evidence under the ignored `build/runtime/work/ocr/`.
- Trade-off: these landed on `dev` without a separate owner confirmation; they can be undone with `git revert` of the five merge points. Nothing irreversible was done today (the earlier deletion of `~/projects/local-ai-evals` is not part of today).

## Ranked risks

1. The live judge sidecar (called by symphron on every message) crashes on a malformed model reply and saves failed calls as judgments that resume never retries (`judge.py:L481-491`, `judge_items.py:L85-132`); `rendered_answers` truncates questions containing 决定 (`judge.py:L174`); `ledgers.read_jsonl` splits on U+2028 (`ledgers.py:L11`). High.
2. Several published numbers come from scripts whose computation does not match their label (audio_zh_sound, align_noisy, asr_zh_numbers, align_eval, align_real2, and others in the ocr list). High; the pages still cite them.
3. The `keep_alive` conflict is still open and now visible as `local-models doctor` exit 1: hindsight sends `15m`, `5m` (three times), `60s`; symphron sends `30m`. The owner must decide (Hindsight's configuration or the sidecar connection). High.
4. `docs/reference/consumers.md` contradicts the catalog and the catalog spec. Medium.
5. Three evaluation virtualenvs under `build/evidence/` (17 GB total evidence directory). Medium.
6. Research not refreshed since 12-12. Low to medium.

## Open for the owner

- `keep_alive` conflict (unchanged since 12-16).
- Whether to open Changes for the review findings, in the order of the end-state plan.
- Whether to land this retrospective and the plan as a docs-only Change.
- Unchanged from 12-16: the 5 new cards waiting for review; the archpub author-side hookup; the dmgr and web-ingestion samples; the e5-small figure on Hindsight's own corpus; the jina reranker licence swap for external delivery.

## Unproved

- Whether each published number is affected, until the fixed scripts are re-run.
- The ocr comments not re-read against source; only the top ones were checked.
- The 12-16 next steps: acceptance on symphron's first 100 real proposals, the re-measure of the 225 after the prompt change, recording sidecar request durations. Not done today.

## Root causes, compared with earlier retrospectives

1. 12-16's root cause 1 (looking at results first, reading the caller's source afterwards) and root cause 2 (for a shared resource, only my own side was checked) are not the cause of today's findings: today's defects were written when the scripts and pages were copied in, and the review was the first time anyone read them end to end. The correction is at the owner: each copied script and page needs one test or check that fails when its label and its computation disagree. Lands in the Change that fixes finding 4 and finding 5 (a docs test that refuses a model choice in `docs/reference/` that contradicts the catalog; pure-function tests for the number parsers).
2. 12-16's root cause 3 (the evaluation input was not compared with the production input before the run) recurs in the judge findings: `judge_items.py` feeds a payload shape the sidecar's `validate` does not always accept, and nothing exercised the failure path. The correction is a test of the failure path, in the Change for finding 1.
3. Same as 12-16 root cause 4 (this repository's boundary was not set): today's five Changes closed the boundary; the review shows the boundary is now in one place, which is why the defects are now visible together.

## Next strategy

Fix the live sidecar and the wrong-number scripts first (P0 in the end-state plan), then catalog verification and docs SSOT, then tooling and runtime layout, then the consumer-side items.
