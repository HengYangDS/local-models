## Context

The guide's host-ticket item names `queue-ticket.py` and what to send to the host admission
record's session. The helper waits in the foreground for the ticket to be released; a session
that runs it in a background shell task can lose the wait when that task ends.

## Goals / Non-Goals

**Goals:** a reader of the guide knows the helper waits in the foreground and how to wait for a
ticket from a background task.

**Non-Goals:** changing `queue-ticket.py`, which belongs to the host admission record's session;
changing the host admission rules.

## Decisions

- **One paragraph in the existing host-ticket item.** The note sits beside the `queue-ticket.py`
  sentence rather than in a new section, so the guide keeps its shape.
- **Keep the dated example in the guide, as its other items do.** The guide already cites dated
  host readings; the 2026-12-26 ticket example sits beside the practice, and the 12-27
  retrospective holds the detail.

## Risks / Trade-offs

- The note describes a caller pattern, not an API; if `queue-ticket.py` gains a detached mode the
  note should follow.
