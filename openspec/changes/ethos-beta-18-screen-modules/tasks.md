## 1. Raise the pin and declare the modules

- [ ] 1.1 Set `"github:HengYangDS/ethos"` to `0.2.0-beta.18` in `.config/mise/config.toml` and
      regenerate `.config/mise/mise.lock`; done when `mise install --locked` resolves and
      `mise x -- ethos --version` prints 0.2.0-beta.18.
- [ ] 1.2 Declare `[screen] modules` in `.ethos/profile.toml` naming
      `src/local_models/core/screen.py` and
      `src/local_models/capabilities/instruction_extraction/judge.py`; done when
      `ethos status --json` on the bumped tool reports no paradigm gap.

## 2. Checks

- [ ] 2.1 Run `mise run check` on the change; done when it exits 0.
