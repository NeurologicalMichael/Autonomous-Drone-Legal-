# Custom Autonomous Quadcopter Flight Controller

**2026-10-08 update:** The corrected larger-drone revision B completion package is
at [Drone completion README](C:/Users/micha/Downloads/Drone_Completion_RevB_2026-10-08/README.md).
It contains the corrected PCB and manufacturing files, CAD/fit verification,
full INAV source and bench builds, wiring, parts/budget and assembly/test guides.
ERC/DRC/parity are zero. The sections below describe the preserved historical
baseline; its unsafe files are not fabrication inputs. The aircraft is physically
unbuilt and untested, and the $100 budget is not met. No purchases were made.

This folder is the local project root for a custom STM32F405RGT6 autonomous
quadcopter flight controller. It brings the firmware scaffold, PCB source,
fabrication package, and engineering review into one place so future Codex tasks
share the same files and safety context.

## Current status

**The PCB revision in this folder is unsafe and must not be fabricated. The
firmware is a host-tested scaffold, not flight-ready software.**

Confirmed PCB blockers include:

- PA2/PA3 are disconnected from the GPS connector.
- `+3V3` and `+3.3V` are separate nets, leaving the MCU supply rail disconnected
  from the intended regulator output.
- LED resistor R4 is entered as `1`, not `1k`.
- ICM-20602 FSYNC is floating although it should be grounded when unused.
- STM32 VCAP capacitors and regulator capacitors are placed/routed too far from
  their devices.
- USB and ground-return routing require redesign and verification.

See `docs/pcb_fabrication_review.md` for the full evidence-backed review.

## Folder layout

```text
firmware/       Portable C firmware scaffold, host tests, and simulator
hardware/
  kicad/
    current_revision_UNSAFE/       Original KiCad source and reports
  fabrication/
    current_revision_UNSAFE/       Original fabrication ZIP
docs/           PCB review and CubeIDE configuration guidance
AGENTS.md       Persistent instructions for Codex tasks in this project
PROJECT_SUMMARY.md
```

## Safe next step

Correct the schematic before writing more board-specific firmware. After the
schematic is clean, update the PCB from it, redo critical placement/routing, run
ERC and DRC, regenerate fabrication files, and perform another review. Only then
should the STM32CubeIDE hardware adapters and bring-up application be created.

## Host firmware test

The portable C modules have been compiled successfully with TinyCC and the unit
tests passed. A CMake project is included under `firmware/`; a normal desktop C
toolchain can build it with:

```sh
cmake -S firmware -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

Passing host tests does not validate the PCB, ESC, physical airframe, sensor
orientation, controller tuning, or flight safety.
