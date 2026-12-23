## 1. Declarations

- [ ] 1.1 Declare the installed versions in `catalog/runtimes.toml` and remove symphron from
      `catalog/consumers.toml`; done when `local-models doctor` reports no difference.
- [ ] 1.2 Add the test that holds the sidecar's model and `keep_alive` to the catalog; done when
      it passes, and fails with either value changed.

## 2. Documents

- [ ] 2.1 Correct the reference pages, the host guide and the changelog; done when no current
      page says that symphron runs the sidecar or calls an older release the pinned one.

## 3. Checks

- [ ] 3.1 Run `mise run check` on the change; done when it exits 0.
- [ ] 3.2 Have the whole change read by a reviewer who has not seen it; done when each finding
      is answered.
