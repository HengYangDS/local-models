## Context

The page follows the record of the 2026-12-18 smoke: each number names its evidence file under
`build/evidence/text-generation/`, which is ignored by Git, and the ticket logs that give the
run times are copied to `build/evidence/text-generation/tickets-20261219/` because the host
admission helper wrote them under `/tmp`.

## Goals / Non-Goals

**Goals:** every measured number of the batch is on the page with its file; comparisons are
made only within one ticket, as the evidence rules require; the runs that failed are listed with
their cause and the Change that fixed it.

**Non-Goals:** measuring the Nemotron tier package beyond its smoke, and a harder task set for
the scored comparison; both are named as not measured.

## Decisions

- **One page for the batch.** The scored comparison, long context and reasoning levels ran on
  one package within one day, so they share one research page; the reference page carries one
  line per finding.
- **The rubric's ceiling is stated.** Both packages pass all sixteen checks, so the page says
  the rubric cannot separate the two quantisations rather than reading equal scores as equal
  quality.

### Reader findings

A reader who had not seen the page checked it against its evidence on 2026-12-19 and reported
22 findings; each is answered on the page or in the reference page:

- A load reading with no file behind it was removed.
- The `off` level is said to have been measured once, not twice; the `xhigh` row says the model
  reached both answers before it set out to compute 3^100 exactly.
- The two reasoning runs' script versions are named, with why the difference most likely comes
  from sampling.
- The scored comparison adds answer lengths and end-to-end times, the q4_K_M share of the cap,
  and that the targets differ in runtime as well as quantisation; the reference page adds the
  resident sizes.
- The sampler's readings are split at admission, the first run's ticket log is kept and cited,
  long context states thinking off and temperature 0, and queue times are the queue file's.
- The limits name which results have no Ollama counterpart, and the branch is rebased onto the
  candidate that holds the `reasoning-off-level` fix before it lands.
- Wording: MiB throughout, the template hash named as the `/props` string, the date's time
  zone, a two-target column header, and "a prompt that fills 131,072 tokens".

## Risks / Trade-offs

- The evidence files are local and can be removed; the page keeps the figures that matter, so a
  missing file loses the raw rows, not the record.
