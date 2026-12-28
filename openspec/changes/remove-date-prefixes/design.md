## Context

The repository still tracks 67 Markdown files whose names begin with a date (`YYYY-MM-DD-...`),
outside the OpenSpec archive directories that the OpenSpec tool names. The owner asked why the
date prefixes were not fixed at the root and judged the repository not yet a productized public
repository. Host-private paths (`~/projects/...`, `/Users/...`) and private repository names also
appear in tracked docs.

## Goals / Non-Goals

**Goals.** No tracked file name begins with a date (OpenSpec archive directories keep the tool's
own naming); dates remain in titles and text; no host-private path or private-repository name in
tracked docs; links and indexes resolve.

**Non-Goals.** Changing measurement data; moving or deleting dated records; changing the catalog's
functional `~` paths that `doctor` reads; changing OpenSpec archive directories.

## Decisions

- **The date lives in the title and text, not the file name.** A measurement record named
  `2026-12-09-qwen4-measurements.md` becomes `qwen4-measurements.md`, with its title and first
  paragraph carrying the date. A daily retrospective becomes `retrospective-YYYY-MM-DD.md`, which
  keeps the date readable without starting the name with it.
- **Frontmatter subjects drop the date.** A subject keeps the capability and the page slug.
- **OpenSpec archive directories stay.** Their names are produced and consumed by the OpenSpec
  tool; renaming them would break its archive lookups.
- **Private paths become neutral words.** `~/projects/local-ai-evals` becomes the absorbed
  evaluation repository; `~/projects/agent-rules/...` becomes the host's shared agent rules;
  `/Users/.../symphron` becomes the consumer repository. Paths the catalog reads with `~` stay,
  because `doctor` needs them.

## Risks / Trade-offs

- Renaming breaks links to the old file names; every link is rewritten and checked.
- A neutral replacement loses the exact local path; Git history keeps the original text.
