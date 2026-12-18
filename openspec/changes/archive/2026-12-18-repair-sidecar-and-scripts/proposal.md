## Why

Two independent reviews on 2026-12-17 (ponytail audit and open-code-review) found three P0
defects. The online judge sidecar crashes or misjudges instead of abstaining, and a failed model
call is recorded as a judgment. Several measurement scripts report numbers that are not the
quantity they name. Long runs lose all evidence when the last step fails, and some defaults delete
or overwrite targets they were not given. The owner asked on 2026-12-17 to fix the P0 group first
(「先修 P0」).

## What Changes

- **Judge sidecar.** The model call and the answer validation share one guard, so any exception
  or malformed answer returns the existing `ambiguous` abstention and the sidecar still exits 0.
  A rendered form reply is cut at the marker the card renderer writes, not at the word 决定.
  Ledger JSONL splits on a newline only. A failed model call is not recorded as done and is
  retried on resume, and each request records its duration. An evaluation row whose previous
  assistant turn is missing keeps a null context, new candidates update the seen set, and the
  p90 latency no longer exceeds the maximum on small samples.
- **Measurement scripts.** Each script below reports the quantity it names: sound playback
  target, TTS sample rate, bed tags, speech-only count and other-class beds; achieved SNR after
  scaling and a separate seed per language; Chinese numeral parsing; English sentence joining;
  only checked real-recording items; scaled measured SNR; music evaluation units; perspective
  corners; relative-path SKIP and word-boundary identifiers in BLINK; the reported model name
  and audio-row filter in multimodal embedding; FLEURS header, unknown corpus value and
  incremental writes in speech recognition. Each parsing or measuring function gets a test that
  needs no model. The affected evaluations are re-run afterwards and their capability and
  research pages updated with the date and the change.
- **Failure safety and destructive defaults.** Long-running evaluations create their output
  directory at the start, append one JSONL row per finished item, and derive the summary from
  those rows. The card renderer creates the `--html` parent directory. The live replay deletes
  only a target carrying its own marker and copies without `.DS_Store`. The OCR pipeline fails
  when its server child exits and checks the served model id before use. The region reorder runs
  its dropped-region guard on every page and never overwrites its input. The review page escapes
  every interpolated value, ignores key shortcuts inside text fields and key repeats, averages
  the two middle timings, and revokes object URLs. The video evaluation stops its process group
  and reports the actual stop reason. Unknown, empty or missing inputs exit non-zero instead of
  producing an empty successful result.
- **Tests.** Each fixed parsing, measuring or guarding behavior gains a regression test that
  fails without the fix and runs without a model.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `judge-sidecar`: any malformed or failed model answer yields an abstention, rendered answers
  split at the form's marker, and a failed call is retried rather than treated as judged.
- `evaluations`: a measurement reports the quantity it names, a long run keeps every finished
  row, destructive defaults refuse unfamiliar targets, and invalid input exits non-zero.

## Impact

- No catalog pin, model choice or evaluation name changes.
- Affected measurements are re-run on the same host with the same fixtures; the capability
  pages and dated research pages cite the new results.
- `docs/reference/capabilities/` pages for the repaired scripts change their numbers where the
  corrected value differs.
