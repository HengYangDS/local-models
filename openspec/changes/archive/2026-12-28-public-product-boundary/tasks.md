## 1. Boundary

- [x] 1.1 Move the 14 retrospectives, `docs/plans/` and the two superseded snapshots to local
      evidence under `build/evidence/` and remove them from the tracked tree; done when no
      tracked file name contains a date outside the OpenSpec archive.
- [x] 1.2 Rewrite the pages that cited them to the current page or drop the link; done when
      every tracked Markdown link resolves.

## 2. Product position

- [x] 2.1 State the product position in README, `docs/README.md`, `docs/research/README.md`,
      the workstation index and `AGENTS.md`; done when no tracked current doc links to or
      cites the removed work records, apart from the history in `CHANGELOG.md` and the
      decision records.
- [x] 2.2 Replace the three private repository names with neutral wording; done when a search
      for the names in tracked docs finds none.
- [x] 2.3 Add DR-0005 and amend DR-0004; update the decisions index and `CHANGELOG.md`;
      done when the records agree with the tree.

## 3. Publication

- [x] 3.1 Declare the GitHub peer's role `public_distribution` and add the public case to the
      publication specification through the change's spec delta; done when `ethos status` and
      `openspec validate --all --strict` pass.

## 4. Checks

- [x] 4.1 Run `mise run check` and the prose gate; done when both pass.
- [x] 4.2 Have the change read against its sources by a reader who has not seen it; done when
      each finding is answered.
