---
subject: local-models:plan:2026-12-13-ocr-pipeline-closeout
role: plan
state: canonical
relations:
  informs: ../reference/capabilities/document-ocr.md
---

# OCR pipeline closeout plan (2026-12-13)

This page is the closeout plan of the GLM-OCR document pipeline, written on 2026-12-13 with status entries through 2026-12-14, translated from the Chinese original, which is in git history at `docs/initiatives/ocr-管线.md` (also cited as `OCR管线收尾计划-2026-12-13.md`). In this record "I" is the agent that wrote it, and "the owner" is the repository's owner. Where it names a script that has since moved, the new path is given; commands and file names as they were run stay as history.

Conclusion: in order of impact, the first item is wiring the reading order settled tonight into the pipeline; the second and third are two run rules, the layout threshold and headers and footers; only last come the gaps from the coverage inventory, filled on demand. Each item states its acceptance; nothing is written as an open-ended "keep improving" that cannot be accepted. I do all of it; only the defaults in the second and third items need the owner's nod.

## Done, taken as given

| Item                | Result                                                                                                                      | Evidence                                      |
| ------------------- | --------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------- |
| Concurrency         | `--max-num-seqs 1` added on the server side; the 7 run scripts already carry it                                             | `build/evidence/ocr-concurrency/`             |
| Headers and footers | `keep-margins.yaml` kept them on pages 5 and 3, with the body unchanged                                                     | `glmocr-margins`, `glmocr-p2-margins`         |
| Reading order       | from the detection model's `order_logits`; reordering by band + column + merging contained columns ran through on two pages | `glmocr-p9/order-probe.txt`, `*/reordered/`   |
| Tickets             | three tickets ran through the full path of `queue-ticket.py`, with START/DONE read from the log                             | `build/runtime/work/glmocr/queue-watch-*.log` |

## First priority: wire the reordering into the pipeline

The owner decided on 2026-12-13 at 21:4x: 「用这个顺序，接进管线」 ("use this order, wire it into the pipeline").

1. Tool: write `bench/ocr/reorder_regions.py` (now `src/local_models/capabilities/document_ocr/scripts/reorder_regions.py`), with paths taken from `bench/paths.py` (now `src/local_models/core/paths.py`) and comments in English; move the algorithm of `build/runtime/work/glmocr/reorder_columns.py` over and tidy it up (from 12-14 the algorithm lives only in `reorder_regions.py`; `reorder_columns.py` has been deleted).
2. Self-check written into the tool: band splitting, merging contained columns, idempotence (reordering an already reordered result changes nothing), asserted on synthetic boxes; the two-page acceptance compares byte for byte with `*/reordered/`.
3. Wiring: the run script calls it after `glmocr parse`, reorders the JSON in the output directory and regenerates the Markdown.
4. Acceptance: rerun page 9 end to end in one ticket (server with `--max-num-seqs 1`), with output byte-for-byte identical to today's trial version; the same for page 3.
5. Risk: the heuristic parameters (band gap 20, column tolerance 30) were tuned only on pages 3 and 9; once wired, use it on the sample book first, and if problems arise, change the parameters, not the decision rules.

Status: done (12-13 23:4x). The end-to-end output of pages 9 and 3 is byte-for-byte identical to the trial version; the first combined ticket failed once because the tool looked only in the top-level directory; this was fixed and rechecked, see the [retrospective](../research/workstation/2026-12-13-retrospective.md).

## Layout threshold: 0.3 or 0.25

Known: 0.25 recovers two more blocks on page 3 (the 「检查输入」 ("check the input") card and the line of explanation below it), and the region counts of pages 5 and 9 do not change; 0.2 gives the same result as 0.25; at 0.05 it merges, folding a whole column into one block (the layout row of the [2026-12-12 coverage snapshot](../research/workstation/2026-12-12-coverage-snapshot.md)).

To do: compare the end-to-end output of 0.3 and 0.25 page by page on pages 5, 9 and 6, list the blocks gained and lost, and then decide whether runs of this book default to 0.25.

Acceptance: one table "page × threshold → region count, blocks gained, side effects", with the conclusion written into the [deployment practice record](../research/workstation/2026-12-12-deployment-practice.md).

Status: done (12-13 23:5x). At the detector level: page 3 30→32, pages 5 and 9 unchanged, nothing lost; end to end: page 3 at 0.25 has two more blocks, zero differences. All 13 run scripts of this book use 0.25; other documents stay at 0.3.

## Whether headers and footers are kept by default

Known: the keep config succeeded on pages 3 and 5; on page 5 the header swallowed the adjacent heading text, on page 3 it did not.

To do: verify on a third page; if it agrees, decide whether runs over the book's directory default to `keep-margins.yaml`.

Acceptance: results for three pages and one decision on the default (mine to make, and revocable).

Status: done (12-13 23:56). Page 9 has 18 blocks = body 14 (unchanged block by block) + header 2 + footer 2; the header text matches the original image at the top of the page, so the earlier "swallowed the heading" was a misreading. Regular runs of this book carry `keep-margins.yaml` by default.

## How far the order reordering reaches

Known: on page 9, 4 positions changed, all of them reversed pairs put right; on page 3, 7 positions, all in the upper half, changing the middle and right columns from a reading interleaved by y to reading one whole column before the next.

To do: run the reordering on pages 5 and 6 and spot-read; if a new page shows misordering, first adjust the parameters or the rules, and only then discuss a default.

Acceptance: a before/after comparison for each page (number of positions changed + spot-reading notes).

## On demand (only when a use case calls for it)

- `potion-code-16M-v2`: test it when there is a code-retrieval use case; Fara1.5 and nemotron stay untested; the evaluation baseline models are kept as references, not deleted.
- Why the 「检查输入」 card scores only 0.278: look into it only when the threshold needs tuning.
- The breakdown of page 5's 0.433 was done on a single page only; to explain another table, use the same sensitivity experiment.

## Process (every ticket, every change)

- Sign START right after queuing (`since` read from the queue file, readings taken from entry-check), and DONE after the run (ADMITTED/RELEASED read from the log).
- A command written into `AGENTS.md` is first run once in this repository on a path without side effects.
- Documents pass Prettier after every edit; every number lands in `build/evidence/`.

## Run parameters and reading rules (set 2026-12-13, moved here from `AGENTS.md` on 12-14)

- Count both ways against the source page: check which part of the page each region falls on, and also whether each part of the page (cards, captions, column titles) has a matching region. Checking only "was anything merged" misses blocks that are missing entirely: on page 3 the four-column split was right, yet not a single region was detected for one card at the top left.
- To find a missing block, look first at its candidate score and the threshold: that time it was `text` 0.278 and 0.277, against a default threshold of 0.3; lowering it to 0.25 recovered them, with no other change on the page. Runs of this book all use `pipeline.layout.threshold 0.25` (measured block by block on pages 3, 5 and 9: only those two blocks of page 3 were gained, nothing lost, nothing merged); other documents have not been measured and keep the default 0.3.
- Regular runs of this book carry `--config keep-margins.yaml` by default, keeping headers and footers as body text (verified on pages 3, 5 and 9: 2 extra header and 2 extra footer entries, the body unchanged block by block); experiment scripts keep their original config, according to what each compares.
- Fix the concurrency before comparing two outputs: the mlx-vlm server does continuous batching by default, and with several sequences in one batch GLM-OCR runs into repetition loops and hits `max_tokens` (at 4-way concurrency, 3 degenerated into one line repeated 28 times); start the server with `--max-num-seqs 1`, and the same 4 ways all match a single request character for character. `pipeline.max_workers` only decides how many requests are in flight at once; it is not a guarantee.
- To judge a block's class, look first at the lines on the page: a grid of column lines plus row lines is a table, while columns with only column lines are text blocks (page 5 has two column lines and five row lines, and `table` is the right call; the bottom of page 3 has only column lines and is read as text blocks).
- The output of `glmocr parse` is read after reordering by `reorder_regions.py`: first split into bands by horizontal gaps, within a band split into columns by left edge, merge a column whose whole x range is contained in another column into that column, then sort by (column, y). The order comes from the detection model's own order head, and neighbouring blocks can come out reversed (on page 9 two blocks differ by only 2 votes, both directions saturated); the run script calls the reordering after parse and exits on failure, leaving no unreordered result behind.
- The 15 near-identical `run-*.sh` were merged on 2026-12-14 into one `bench/ocr/run_glm.sh` (since replaced by the module `src/local_models/capabilities/document_ocr/pipeline.py`): page or directory, output directory, config, threshold, workers, port, sequence count and log tag are all parameters, and the defaults are this book's regular run (0.25, `keep-margins.yaml`, `--max-num-seqs 1`, 4 workers).

## Risks (by consequence)

1. The reordering heuristic may lose accuracy on other layouts: the parameters were tuned on only two pages (medium).
2. The side effects of 0.25 have not been measured on other pages (medium).
3. A new script that leaves out `--max-num-seqs 1` or skips the reordering silently falls back to the old behaviour (low, but hard to notice).
4. The possibility that the order model errs on more pages has not been ruled out (medium).
