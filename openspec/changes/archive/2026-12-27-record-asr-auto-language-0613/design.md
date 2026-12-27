## Context

`local-models eval speech-recognition cer --corpora fleurs --limit 100 --auto` leaves the language
to the model for the first 100 FLEURS clips; the 2026-12-17 run recorded that as `auto_tail` in
its result JSON, and the 2026-12-23 run on mlx-audio 0.6.13 did not include it.

## Goals / Non-Goals

**Goals:** record the 0.6.13 result for the same 100 clips, say whether the text changed, and
update the two places that list the check as not repeated.

**Non-Goals:** changing the model choice; a new script; re-running the noise or clean sets.

## Decisions

- **One new dated research page.** The 2026-12-23 pages stay as they are; the new page carries
  the auto check and links to them.
- **Compare text, not only the rate.** The two models' 0.6.13 output is compared with the
  2026-12-17 `auto_tail` rows and with the 0.6.13 clean rows.

## Risks / Trade-offs

- One run, 100 clips, read speech only; the page repeats the corpus limit.
