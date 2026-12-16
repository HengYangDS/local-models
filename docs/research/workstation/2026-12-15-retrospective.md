---
subject: local-models:research:workstation:2026-12-15-retrospective
role: history
state: canonical
relations: {}
---

# Retrospective of 2026-12-15: local-models

This page is the daily retrospective of 2026-12-15, kept as a dated record. It is translated from the Chinese original, which is in git history at `docs/retro/2026-12-15.md`. File and page names are those of that day; where a page has since moved, its link points to the page that now holds its content, and moved scripts are named by their current path.

It covers the period after the last change to the 12-14 retrospective (from 12-14 23:14 `6f3dcd9` to 12-15 11:0x). All of today's work hangs on the first two items of the 12-14 plan: wiring the symphron judge layer into the product repository and completing its evaluation rule; along the way, three retrieval-layer records and one OCR end-to-end page.

## Goal and result

12-14 left three open questions: harmful misrecords could not be measured with the record labels, the three retrieval-layer items were not written down, and `run_glm.sh` had no end-to-end run. All three were closed today, and the symphron-side connection was implemented to the 12-14 contract and verified once against the real local-models sidecar.

## Facts and evidence

- **Harmful misrecords recomputed on fine-grained labels: 0.** `unrelated` means "did not become an entry", not "carried no instruction". I read the 39 not-kept messages of the ninth batch one by one against each one's own previous agent message and wrote the result to `build/evidence/symphron-samples/labels-split-225.jsonl` (receipt 11, answer 6, task 6, requirement 5, question 4, nudge 3, ack 3, decision 1). The 5 earlier judged goal/constraint all fall under `requirement`; they are duplicate proposals, not misrecords. `score.py --by safety --split` recomputes it as 0, printed side by side with the 5 under the record labels. Commit `16f22be`.
- **Three retrieval-layer items written down**: e5-small has no number on Hindsight's own corpus and is recorded as unmeasured; the two embedding defaults are not preset, and will be measured when a quality-first consumer appears; semble's Chinese queries do not work, so use `rg`; jina reranking is cc-by-nc-4.0, so for external delivery switch to Qwen3-Reranker. Written into the section "how the retrieval layer is used now" of `docs/coverage.md` (now [the capability reference](../../reference/capabilities/README.md)), commit `89ee3f3`. The same section also improved the tool table of `docs/running.md` (now [Running on this host](../../guides/running-on-this-host.md)) (`score.py --by …|safety --split`).
- **OCR end to end on one page**: `run_glm.sh` on the sample page `evidence/loose/ocr-page.png`, one ticket (queue `01797303861043936000-12927-534d783bbb69e594.json`, queued 03:04:21Z, admitted 11:05:11, released 11:05:23, exit 0, wall clock 12 seconds). Output 6 regions (text 4, table 1, formula 1), the table as HTML and the formula as `$$`. The evidence is in `build/evidence/ocr-e2e/README.md`; the coverage table gained this number, commit `f9e4214`.
- **The cross-repository contract check found a real defect in symphron**: feeding the input symphron builds directly to `build_prompt`/`decide` in `bench/symphron/symphron_judge.py` (now `src/local_models/capabilities/instruction_extraction/judge.py`), the fields on both sides line up; but when built with a transcript path that does not exist, the read function that takes the previous message throws `FileNotFoundError`, and the hook has no catch outside `_payload`, so it would crash the Stop hook. It now returns None when it cannot read, and `propose` records a build failure as an abstention. symphron-side commit `cc54b5c`.
- **The real sidecar's failure path was verified too**: with the sidecar pointed at an Ollama port that does not exist, the hook recorded `model call failed: URLError … Connection refused` as an abstention, Stop returned None, and the state was still done. The temporary directory has been deleted.
- Commits: local-models `16f22be`, `89ee3f3`, `f9e4214`; symphron work lane `bd70a3a`, `32ff19b`, `cc54b5c`, `9b87321`.

## Root causes and corrections

- **The mismatch between criterion and metric was planted yesterday**: the ninth batch took "not kept in the record" directly as "carried no instruction", so the conclusion could only stop at "5 items need a person to read them one by one". The correction is not a changed threshold but an extra layer of labels; this layer has to come with every evaluation from now on, or the same conclusion needs another manual read. Where it landed: `labels-split-225.jsonl` and `score.py --split`.
- **Writing the interface once on each side means it drifts**: if symphron's input building can be read once by the real sidecar, an edge case like a missing transcript shows on the spot; running only its own stub tests cannot find it. Correction: a cross-repository contract needs at least one side verified once against the other side's real implementation; today this was done with a temporary script that went into no repository, and next time it should be fixed as a one-line replayable command.
- **One end-to-end page dragged on for a day**: the 12-14 retrospective listed it as unproved because it needs the GPU and a ticket, and it was ranked behind other things. Today a 12-second ticket finished it — not a matter of cost, but of not being scheduled that day. Correction: any unproved item that one ticket can close is scheduled the same day.

## Risks (by consequence)

1. There are only 39 fine-grained labels, and I read them alone; the figure "harmful misrecord 0" holds only for the messages of the ninth batch, and another batch needs relabelling (medium).
2. The acceptance of the symphron connection is still on offline samples; the first 100 in real use wait until it lands and the sidecar is wired in (medium).
3. OCR's `--config` path (keeping headers and footers) was not run today; by default they are dropped (low).

## Unproved

- The sidecar's actual latency inside the symphron hook: today verified the failure path and the input building; the p50 inside the hook was not measured on this host's Ollama.
- Whether the fine-grained labels can be reused as a rule for other batches: there is no second batch of judging to verify it.

## Next steps

1. symphron: handle the independent review item by item when it comes back, run the full proof, land it; after landing, wire in this host's sidecar and accept the first 100 real proposals against the three acceptance criteria of 12-14.
2. archpub's author side (the second consumer): add structural validation to `model.json` generation.
3. On-demand items: dmgr, web-ingestion, music and video, waiting for real samples.
