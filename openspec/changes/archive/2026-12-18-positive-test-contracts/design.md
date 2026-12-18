## Context

The rule comes from the owner's instruction of 2026-12-19, relayed by the openai-responses-proxy
session; the shared rule "Positive contracts and minimal verification" already prefers positive
contracts to catalogs of negative fixtures. A scan of the suite for `not in`, `assert not`,
`not any`, `!=` and `not ....exists()` found 32 sites in 16 files.

## Goals / Non-Goals

**Goals:** each test states what the code must produce, exactly enough that an unexpected extra
file, key, line or value fails it.

**Non-Goals:** changing scripts or their behaviour; rewriting refusal tests that already assert
the refusal message; adding tests for behaviour that has none.

## Decisions

- **A refusal or a dry run is a closed directory listing.** "Nothing was written" becomes the
  exact sorted listing of the test's directory, usually only its input, so any stray output
  fails.
- **A line, a row or an event is an exact value.** Printed output, a saved JSONL row, an
  emitted event's key set and a built command are compared whole, not searched for one absent
  part.
- **A predicate is compared with `is False` or its exact tuple**, so a `None` or an empty string
  in place of `False` fails.
- **Escaping is an allow-list.** The review-page test keeps its check that card values are
  escaped, stated as the exact set of template expressions left after removing `esc(...)`
  calls; a new unescaped expression fails until it is reviewed and listed.
- **Assertions that only repeat a positive one are removed**: the old constants of the noisy
  alignment cases (the `CASES` equality already fixes them) and the second check of the
  one-consumer conflict (its `found ==` already fixes the list).

## Risks / Trade-offs

- [Exact listings and exact outputs fail on a harmless new line or file] -> That is the point of
  a closed set; the test then names the new output, which a reviewer accepts or rejects.
