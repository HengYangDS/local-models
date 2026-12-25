## Context

The Nemotron tier package is served by `llama-server` 1.2.0 (build 13368, commit 7b923e60a) as
GGUF Q4_0 (67.1 GiB) plus its BF16 mmproj (1.6 GiB). The host's memory guard refuses a load
unless the package files plus 8 GiB fit in the memory `vm_stat` shows available; the
long-context evaluation, the waiting script required 90,607 MiB available (78,607 plus 12 GiB
for KV and prefill). In the night of 2026-12-25 to 2026-12-26 the waiting script unloaded
Hindsight's launchd services when available memory cleared its threshold, ran
`llama-reasoning` in one ticket and `llama-long-context` in two, and restored the services
afterwards; its log is `build/runtime/work/nemotron-wait/waiter.log`.

## Goals / Non-Goals

**Goals:** record what the package has measured on this host as of 2026-12-26, with its
evidence, and name what has not been measured.

**Non-Goals:** changing the chosen model; measuring anything new; retrying the five
long-context cases that returned 503.

## Decisions

- **A new page, not an edit of the 12-24 page.** A research page keeps what was measured on its
  date; the 12-24 page stays as written and the new page records the later run.
- **The one needle hit is recorded with its position.** Only `edge-00` has a result; the page
  and the reference page say so instead of calling long context passed.
- **The first long-context ticket is recorded as serving no prompt.** Its six Errno 49 failures
  are evidence about the attempt and not about the model.

## Risks / Trade-offs

- The reasoning-level result is one question at each level; the rubric is at its ceiling and
  does not compare quality between packages.
- Whether the pressure stop on the second prompt was caused by KV growth or by the prefill
  was not sampled; the server log shows `edge-10` was being prefilled when the watchdog
  cancelled it.
