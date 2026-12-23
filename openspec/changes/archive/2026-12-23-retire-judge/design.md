## Context

`catalog-follows-host` removed symphron from the consumers on 2026-12-23 and left the sidecar in
place, because retiring it was the owner's decision. The owner has now made it.

## Goals / Non-Goals

**Goals:** no code, test, specification or current page describes a sidecar that can be run; what was
measured can still be read and checked.

**Non-Goals:** changing the `keep_alive` of 15 minutes, which Hindsight's entries still send and the
owner set; removing the `runs` declaration from the catalog format; editing dated records beyond a
note.

## Decisions

- **`omitted`, not deleted from the catalog.** The catalog lists what this host deliberately does
  without, with the reason. Someone who asks for the capability finds the answer there.
- **The reference page goes, the research pages stay.** Only a chosen capability has a reference page.
  Its numbers were read against the two research pages, which hold them all. It had one of them
  wrong: the 225 labelled messages are all distinct, and the record kept 186 of them. The note on
  the pages adds what only the reference page said, an evidence path and the symphron release that
  `live-replay` needs.
- **The specification capability is retired through `retire_capabilities`.** OpenSpec then deletes the
  emptied main specification at archive, which it refuses to do without that marker.
- **The rule about checking a path continues under a new name.** Its scenario was the live replay,
  and OpenSpec refuses a modified requirement that drops a scenario. The new one names the
  reordering of regions, whose refusal has a test.

## Risks / Trade-offs

- Bringing the sidecar back means restoring it from Git and fitting it to its new caller. The commit
  `aacc972` holds it.
- The retired tests covered the shared core modules in passing. The core modules' own tests cover the
  same lines without them.
