## Context

Two releases, 0.2.0 and 0.3.0, were cut through ETHOS in one day. Each hit a step that no page
stated: `main` is moved only by `ethos land --release` under the signed tag, `main` and the tag
are published in separate probes, and `origin/dev` needs its own publish after closeout.

## Goals / Non-Goals

**Goals:** one guide that states the release steps in order and the two mistakes seen, so the
next release does not rediscover them.

**Non-Goals:** changing the release policy or the ETHOS commands; documenting ordinary Change
work, which `AGENTS.md` and the ETHOS guidance already cover.

## Decisions

- **A guide under `docs/guides/`, not a decision record.** Nothing about the repository's
  layout or policy changes; this is a how-to.
- **Steps and pitfalls only.** Each step names the command and the expected check, and the
  closing section names the two misses of 0.2.0 and 0.3.0 that the order prevents.

## Risks / Trade-offs

- The guide restates commands that ETHOS owns; a future ETHOS change could make a step stale,
  and the guide is updated when that happens.
