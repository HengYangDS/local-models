## 1. Pin and converge

- [x] 1.1 Set `"github:HengYangDS/ethos"` to `0.2.0` in `.config/mise/config.toml` and regenerate
      `.config/mise/mise.lock` with native `mise lock`; done when the lock holds 0.2.0 on all
      three platforms with `provenance = "github-attestations"`, no beta.18 entry remains, and
      `mise install --locked` resolves it.
- [x] 1.2 Converge the hook runtime to 0.2.0 from the lane with `ethos hook install`, `--runtime` naming the installed 0.2.0 runtime and `--reason ...`; done when `ethos status --json` on the lane runs under 0.2.0 with no required gap.

## 2. Checks

- [x] 2.1 Run `mise run check` on the change; done when it exits 0.
- [x] 2.2 Check the paradigm report on the lane head under 0.2.0; done when `ethos status --json`
      has no required gap.
