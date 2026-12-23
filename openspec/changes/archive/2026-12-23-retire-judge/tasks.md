## 1. Remove

- [x] 1.1 Delete the package, its tests and its reference page; done when no tracked file outside
      history imports or starts them.
- [x] 1.2 Retire `judge-sidecar` and trim `evaluations` in the specification; done when
      `openspec validate --strict` passes.

## 2. Say what is true now

- [x] 2.1 Set `instruction-extraction` to `omitted` with its reason, and correct the pages, the
      guide, the profile and the comments; done when no current page says that the sidecar can be run.
- [x] 2.2 Note the retirement on the two research pages; done when both name the date and a commit
      that holds the code.

## 3. Checks

- [x] 3.1 Have the whole change read by a reviewer who has not seen it; done when each finding is
      answered.
- [x] 3.2 Run `mise run check` on the change; done when it exits 0.
