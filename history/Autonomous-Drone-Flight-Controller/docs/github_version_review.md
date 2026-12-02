# GitHub version review

Reviewed 2026-09-05 (America/New_York).

## Version baseline

- Remote: https://github.com/NeurologicalMichael/Autonomous-Drone-Legal-.git
- Branch: `main`; HEAD: `6224761c109f45a506a34c78f83bbffb53d21db3`.
- Latest commit: 2026-09-04, `Map Git author identity to Michael Breibart`;
  only `.mailmap` changed. Previous artifact upload: `0385fc2`, 2026-08-27.
- The workspace root is a standalone snapshot, not a Git repository.
- `upstream-review/` is a separate, clean clone tracking `origin/main`.
- GitHub contains a fabrication ZIP, manufacturing handoff PDF, STL, WebP,
  minimal README and `.mailmap`. It contains no firmware, editable KiCad
  schematic/PCB, project summary, or project safety instructions.

## Comparison and findings

The remote fabrication ZIP and local
`hardware/fabrication/current_revision_UNSAFE/Finished_Autonomous_Drone_PCB_Fab.zip`
have identical SHA-256 hashes:

`18DE3CDF1B73A413BEDD90DE7216E8AE7F0E71E7A58B40885F7A9A3303CCAC5C`

Consequently, the latest remote package does not correct the documented PCB
blockers. The fabrication review remains controlling; no new ERC/DRC or
independent electrical review was performed in this familiarization pass.

The remote manufacturing PDF lists intended parts including TPS7A2033PDQNR and
ABM8W-12.0000MHZ-8-D1X-T3. These are documentary inputs, not proof of corrected
schematic values, footprints or connectivity. Its approximately 35 x 35 mm
dimension, supply-net statement and silkscreen-only warning claim conflict with
the local source-based review. Retain the reviewed 43.05 x 47.05 mm envelope.

The supplied firmware summary matches the local source inventory, with limits:

- Existing tests cover battery conversion, PID limiting, one mixer case and
  basic state transitions; there are no motor-backend or IMU-driver tests.
- The state machine does not directly invoke the motor abstraction on faults.
  Integration must explicitly couple failsafe transitions to safe outputs.
- Arming has health flags but no timing, command-freshness or low-throttle gate.
- Motor output clamping does not reject NaN; initialization marks the object
  initialized before the initial safe write succeeds. Backend error handling
  and recovery need a defined policy.
- `firmware/Core/Inc/board_config.h` includes unverified 400 Hz / 1000-2000 us
  PWM defaults. They must not be treated as selected ESC requirements.
- `docs/cubeide_setup.md` recommends generating hardware adapters immediately;
  that is superseded by AGENTS.md and the fabrication review's hardware gate.
- Compilation and passing tests are historical claims from the local README.
  Tests were not rerun during this review; cmake/gcc/clang/tcc were not found
  on the current shell PATH.

## Future version updates

Run Git operations inside `upstream-review`, not the workspace root:

```sh
git status --short --branch
git fetch origin
git log --oneline HEAD..origin/main
git diff --stat HEAD..origin/main
git diff HEAD..origin/main
git pull --ff-only origin main
```

Inspect changes before integrating them; retain local work if the checkout is
dirty or histories diverge. Do not use reset/clean to force an update. These
commands update only the clone; they do not synchronize the local firmware or
hardware directories. Record reviewed commit hashes and compare fabrication
artifacts whenever upstream changes. A newer commit or handoff PDF does not
establish fabrication readiness.

The Windows sandbox uses a different account from the cloning account. If Git
reports dubious ownership, use a command-scoped `-c safe.directory=<absolute
clone path>` for this known clone; no global safe-directory setting was changed.

Next engineering milestone remains corrected KiCad sources, verified component
values/MPNs and geometry, followed by ERC/DRC and another fabrication review.
ESC/GPS selection, command link, sensor/body axes and motor geometry remain
UNKNOWN / NEEDS VERIFICATION.
