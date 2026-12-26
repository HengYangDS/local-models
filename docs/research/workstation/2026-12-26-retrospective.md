---
subject: local-models:research:workstation:2026-12-26-retrospective
role: history
state: canonical
relations: {}
---

# Retrospective of 2026-12-26: local-models

This page covers the period since the [retrospective of 2026-12-25](2026-12-25-retrospective.md),
from the end of 12-25 to about 17:52 on 12-26. Times are local (UTC+8). Paths under `build/` and
`/tmp` are on this host and not in Git.

## Goal and result

The owner's theme, set on 2026-12-16, is local-model best practice for two targets: this Mac, whose
128 GiB is shared with other work, and a single card with 96 GB of video memory. In the period the
Nemotron tier package's two missing evaluations were recorded; the owner asked (06:04 and 06:05)
for a deeper and complete survey of quant-finance model kinds, and at 07:42 to keep going on the
unproved and undone items; the 2026-12-26 survey was then split into one candidate page per
capability; and the one-page HTML reference for the quant-finance department was rechecked (14:31),
re-rendered with answer-me-with-html, and on the owner's word (14:44, 16:44) rendered with archify
explainer and adopted as the canonical page.

Six Changes from this work reached `dev` in the period: `record-nemotron-results` (archive `d224bbe` 05:14),
`quant-finance-model-survey` (archive `b7eb64a` 05:47), `daily-retrospective-1225` (archive
`3417ba1` 06:12), `quant-finance-capabilities` (archive `12dbbac` 07:02),
`quant-capability-research-split` (archive `375478f` 07:59) and `quant-chosen-capability-research`
(archive `ac87ed9` 12:20). Another session's Change `rebind-ethos-0-3-0-beta-1` moved `dev` from
`375478f` to `b2a4e3a` at 10:39; the chosen-split lane was cut from `b2a4e3a`.

## Facts and evidence

- **The Nemotron tier package's two evaluations ran in the night.** The record
  `docs/research/text-generation/2026-12-26-nemotron-reasoning-and-long-context.md` was written
  in `eedb80c` 04:57 and amended in `6a3a5bb` 05:13; `record-nemotron-results` was archived in
  `d224bbe` 05:14. Its proof ticket `build/runtime/work/nemotron-wait/proof-nemotron-results.log`
  was queued 05:15:47, admitted 05:18:31 and released 05:19:54 exit 0. The record page says the
  reasoning ticket was queued and admitted 2026-12-26 03:39:29; the math question passed at all three levels of the thinking switch, and one of six
  long-context needle cases was answered before the server was stopped on memory pressure.
- **The quant-finance survey became a map of capabilities.** `e539db6` 05:34 added
  `docs/research/quant-finance/2026-12-26-quant-finance-model-survey.md` (442 lines); `2c16a65`
  05:45 answered the independent reading; archive `b7eb64a` 05:47. Proof ticket
  `build/runtime/work/proof-20261226-quant-survey.log`: queued 05:48:04, admitted 05:53:24,
  released 05:54:44 exit 0.
- **Six omitted capabilities were added to the catalog.** The owner's request of 06:04 and 06:05
  went to three read-only expert agents; `952f810` 06:47 added `entity-relation-extraction`,
  `anomaly-detection`, `symbolic-regression`, `causal-inference`, `policy-learning` and
  `pii-redaction` to `catalog/capabilities.toml` (33 to 39 capabilities), with a research
  directory for each; `cc087a6` 07:00 answered the reader; archive `12dbbac` 07:02. Proof ticket
  `proof-20261226-quant-caps.log`: queued 07:02:58, admitted 07:28:39, released 07:30:03 exit 0.
- **Four omitted candidate lists moved to their capability directories.** `56065d3` 07:52 moved
  the translation, time-series forecasting, tabular prediction and safety filtering tables;
  `4facb00` 07:59 answered the reader; archive `375478f` 07:59. Proof ticket
  `proof-20261226-quant-caps-split.log`: queued 07:59:58, admitted 08:00:17, released 08:01:39
  exit 0.
- **The chosen capability tables moved as well.** `ad35cc6` 12:06 wrote twelve candidate pages
  (eleven chosen capabilities and `code-completion`, 70 rows), three new README indexes and nine
  README lines, and replaced the survey's capability tables with links; `6d52e37` 12:18 answered the
  reader; `16b05f4` 12:19 ticked the tasks; archive `ac87ed9` 12:20. Proof ticket
  `proof-20261226-quant-chosen-split.log`: queued 12:20:58, admitted 12:47:08, released 12:48:32
  exit 0. The split rules: C1 to `text-embedding`, `multimodal-embedding` and `code-retrieval`;
  D1 to `text-generation` and `visual-understanding`; D2 to `text-generation`; the section I code
  models to `code-completion`; the streaming row stays on the speech-recognition page with its
  capability `streaming-speech-recognition` named.
- **The 12-25 retrospective landed.** `5a1fef5` 05:59 wrote the page, `4029b2e` 06:11 answered
  the reader, archive `3417ba1` 06:12. Proof ticket `proof-20261226-retro-1225.log`: queued
  06:13:22, admitted 06:15:11, released 06:16:31 exit 0.
- **The HTML reference page was rechecked and re-rendered.** On the owner's request of 14:31 the
  draft `/tmp/quant-guide-v5.md` was compared with the capability pages and the survey; six
  discrepancies were fixed and the answer-me-with-html page was rendered to
  `build/artifacts/quant-rtx-6000-pro.html` (255.6 KiB). The fixes: two missing XuanYuan rows in
  the finance LLM panel; four BF16 estimates; the ESG-BERT licence note; Kronos sizes and the
  tokenizer row; the row label that held PyOD; notes for the new structure and the two catalog
  chosen models.
- **The page was moved to archify explainer.** `git check-ignore -v` showed `/build` at
  `.gitignore` line 3 and the page is not tracked. After a tool survey (quarto 1.11.10, pandoc
  3.15 and typst 0.15.1 are installed), archify explainer and quarto were both tried from 14:49 (archify finalize ran at 14:54):
  archify output 1.5 MB, 21 panels, 3-column tables, a capability tree and a workflow; quarto
  output 4.5 MB with the 21 original sections and a table of contents. On 16:44 the owner chose
  archify; the canonical `build/artifacts/quant-rtx-6000-pro.html` is now the archify render,
  the answer-me-with-html copy is kept as `quant-rtx-6000-pro-answer-me-with-html.html`, the
  quarto trial was removed, and the source draft is
  `build/artifacts/archify-explainer-20261226-1455/candidate.archify.md`.

## Root causes and corrections

1. **The HTML draft drifted from the repository after the capability splits.** The 14:31 recheck
   found six discrepancies: rows and figures written from memory or before the split (the two
   XuanYuan rows, four BF16 estimates, the ESG-BERT note, the Kronos sizes, the PyOD row label)
   and notes missing for the new structure. Correction: the recheck pass and the re-render; the
   archify draft is now the source, and future edits go through `finalize explainer` on that
   draft.
2. **The first quant Change wrote files before its prewrite and used non-template headings** (the
   session found; no log records these refusals). `openspec_template_heading_missing` for the
   design headings ("Goals and non-goals" and "Risks and trade-offs") and
   `openspec_material_path_uncovered:CHANGELOG.md`; the order was fixed from the next Change on. Correction: exact template headings `## Goals / Non-Goals` and
   `## Risks / Trade-offs`, and the prewrite paths list `CHANGELOG.md`; the prewrite now comes
   before any edit.
3. **The chosen-split ticket had two command-line slips.** `queue-ticket.py` first wrote
   `REFUSED: ETHOS_ACTOR is not set; nothing queued` at 12:20:29 (logged in
   `build/runtime/work/proof-20261226-quant-chosen-split.log`); the rerun with the actor set
   queued at 12:20:58. The session found that `ethos lane archive-change` then returned
   `expect_head_mismatch` for the 7-character head `16b05f4`; the full 40-character head
   archived. Correction: export
   `ETHOS_ACTOR` in the same shell before queueing, and pass the full head hash.
4. **A pre-commit hook blocked a CHANGELOG commit** (the session found; the hook's refusal is not
   kept in the repository). `pre_commit_markdown_spacing:CHANGELOG.md:11` refused the new Added
   bullet because it had a blank line before it; list items without a
   nested block take no blank line between them. Correction: removed the blank line and
   committed `ad35cc6`.
5. **The chosen-split reader found a self-contradiction about the streaming capability.** The
   survey and the reference index said every capability the survey names had a candidate page,
   but `streaming-speech-recognition` has none; its row stays on the speech-recognition page.
   Correction: reworded to "the scenario map names" and named the streaming capability on that
   page (`6d52e37`).
6. **The archify draft failed its first finalize** (the session found; the failed receipt is not
   kept). A panel and the workflow shared the id `system-flow` (`explainer/parse-diagram`), and
   two paragraphs had five sentences and over 80 reading units. Correction: renamed the workflow
   id to `system-flow-diagram` and split the two paragraphs; `finalize explainer` then passed
   with no diagnostics.
7. **The waiting script's window opened on 12-26 at 03:39:28** after the 12-25 change to waiter
   v2 (`waiter.log` records the window taken and `nm-reasoning-2` queued; the ticket was admitted
   03:39:29); this is the carried correction of 12-25 and worked as intended (one needle answered
   before memory pressure stopped the server).

## What worked

- The committee of three read-only expert agents gave the capability classification for the
  survey: every model kind mapped to a capability, six new omitted entries with reasons, and the
  non-capability kinds (libraries, solvers, benchmarks, fine-tuning bases) named as such.
- Every Change went through the same path: lane prewrite, `mise run check`, an independent
  reader, archive, a full proof under a host ticket, land, closeout, publish to `dev`, and lane
  retirement. All six proof tickets in the period were released exit 0.
- The independent readers found real errors before landing on each Change (the session's
  counts; the reader-answer commits are `cc087a6`, `4facb00`, `6d52e37`): eight on
  `quant-finance-capabilities`, three stale references on the split, one wording contradiction
  on the chosen split, and corrections on the 12-25 retrospective and the Nemotron record.
- The recheck of the HTML page against the repository found six discrepancies before the owner
  read it; trying both tools before choosing made the choice a comparison of real output.

## Decisions taken under delegation

- The six new omitted capabilities and their names; the survey map that ties every model kind to
  one capability; the non-capability kinds stay in the survey page. Revert the commits to undo.
- The candidate tables moved from the survey to `docs/research/<capability>/` in three Changes,
  with the split rules listed above; the survey now links to them. Revert the commits to undo.
- The HTML page moved from answer-me-with-html to archify explainer; the old copy is kept as
  `build/artifacts/quant-rtx-6000-pro-answer-me-with-html.html`, the quarto trial was removed,
  and the draft remains at `/tmp/quant-guide-v5.md` for the old page and under
  `build/artifacts/archify-explainer-20261226-1455/` for the current one. Revert by rendering the
  old draft again.

## Risks (by consequence)

1. **No RTX 6000 Pro measurement exists on this host (high for the 96 GB target).** Every memory
   figure on the HTML page is an estimate from the parameter count; the page says so.
2. **The archify page compresses tables to three columns and was not reviewed in a browser
   (medium).** Detail that sat in the 5-6 column tables was merged into the third column; the
   archify finalize gates passed, but no visual review was done.
3. **Undeclared licences remain (medium).** finbert-tone, FinancialBERT, ESG-BERT and alphagen
   declare no licence; Decision Transformer from 12-25 is also undeclared. External use needs the
   authors' permission.
4. **The candidate pages are unmeasured candidate lists (medium).** The catalog's chosen model
   for `text-classification` and `visual-understanding` is the general LLM Qwen4-35B-A3B, not a
   domain classifier; the pages note this.
5. **The HTML page and its draft live in ignored `build/artifacts/` and `/tmp` (low).** A cleared
   build loses the page; the draft under `build/artifacts/archify-explainer-20261226-1455/`
   recreates it.
6. **Large evidence under `build/evidence/` is still held (low).** No consumer has released it.

## Waiting on the owner

- Whether the two CI guests may be stopped from the queueing of a Nemotron run to its end. Open
  since 12-19; not pressed in this period.
- Whether 15 minutes is still the right `keep_alive` after the judge sidecar was retired (carried
  from 12-24).
- Whether a llama.cpp build with Dory 2.0 support should be made for the 4B model.
- Whether the department has read the archify page in a browser and whether any panel needs a
  change (new).

## Unproved

- Any figure for the RTX 6000 Pro from a measurement; all are estimates from parameter counts.
- Whether the archify page displays correctly in a browser at the reader's window size; only
  the automated finalize gates ran.
- Whether the page covers every model kind the department needs; no department reader has
  confirmed it since the 12-26 rework.
- Whether Dory 2.0-4B runs on this host once llama.cpp knows `dory2`.

## Next steps

1. The owner reads the archify page in a browser; if a panel changes, edit
   `build/artifacts/archify-explainer-20261226-1455/candidate.archify.md` and rerun
   `finalize explainer`, or patch one panel with `archify patch explainer`.
2. On the owner's word, build a llama.cpp with Dory 2.0 support and try the 4B model.
3. Carry the two open CI and `keep_alive` questions.
4. If a department reader asks for a separate candidate page for
   `streaming-speech-recognition`, split its row out of the speech-recognition page.
5. When a 96 GB card is available, measure the estimates on the page; no host measurement exists
   today.
6. The 12-26 work ends with this page; the 12-27 work gets its own page.
