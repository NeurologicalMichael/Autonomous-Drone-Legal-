# Larger drone completion package — revision B, 2026-10-08

The corrected controller design, manufacturing exports, preserved frame CAD, integration adapter, waypoint-capable INAV source, compiled **BENCH** firmware, configuration, mission generator, wiring and verification evidence are included. No purchases or orders were made. The PCB has not been manufactured, and no physical flight testing has occurred.

**The $100 additional-parts budget does not cover this complete build.** Eight selected core purchases total **$242.38** at observed listing prices. The complete planning estimate is **$474.92**, including explicitly unquoted PCB/assembly/accessory/shipping/tax allowances. The exact delivered total remains unknown until supplier quotes and delivery charges are available. See [parts and budget](docs/parts_and_budget.md).

## What was completed

| Deliverable | Verified result |
|---|---|
| Corrected KiCad schematic/PCB | 47 electrical components, four mounting holes; zero ERC issues, zero DRC issues, zero unconnected items and zero schematic parity errors; no ignored checks or DRC exclusions |
| Manufacturing set | Four copper Gerbers, masks, silkscreen, paste, outline, job file, separate PTH/NPTH Excellon drills, drill maps/report, exact-MPN BOM, 47 matching top-side placement rows and assembly drawing |
| Frame and populated-board integration | Original five frame STLs preserved; independently measured 35 × 38 mm / Ø2.2 PCB mounts and 9 mm opposing motor holes; STEP collision checks pass for stated component/cable envelopes; accessory 20 mm ESC adapter supplied |
| Printed mass | Fresh slicing estimates 118.79 g for the five frame parts; actual printed mass is still unknown |
| Firmware | INAV 9.1.0 integrated for the actual F405 pin map; ARM ELF/HEX/BIN built; USB attach gating, normalized motor boundary, strict arming checks and independent watchdog added |
| Software verification | 41 active upstream host tests, 10 SITL mission/startup tests, 51 real CLI configuration commands, eight mission-generator tests and a 1,001-point motor-command sweep pass |

The compiled firmware **cannot arm**. Deliberate Configurator motor tests can spin motors: remove all propellers before connecting an ESC. Compilation and these tests establish software/artifact checks, not flight safety. The source includes the full estimator, calibration, PID, mixer, GPS, command link, failsafe, waypoint, return and landing implementation; orientation and controller gains still require hardware acceptance and tuning.

## Files and sequence

1. Read [board review](docs/board_review.md), [parts/budget](docs/parts_and_budget.md) and [remaining blockers](docs/remaining_blockers.md).
2. Review `hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pro`. Its schematic, board and local libraries are the corrected sources. `mechanical/models/` must remain in the package's relative location.
3. `manufacturing/` is the generated manufacturing export set. Read its [fabrication instructions](manufacturing/README.md) before submitting a quote or releasing assembly. Vendor DFM/stack approval and the listed component checks remain outstanding; no supplier has accepted a fabrication order.
4. `mechanical/` contains the five preserved frame STLs, master STEP, populated controller STEP, complete envelope assembly and ESC adapter. [Mechanical results](docs/mechanical_fit.md) describe the checked envelopes and physical limitations.
5. `firmware/builds/` contains the locked bench firmware. `firmware/inav/` contains the full corresponding source and licenses. Follow [firmware instructions](docs/firmware.md), [wiring](docs/wiring.md) and [assembly](docs/assembly.md).
6. Work through the [test checklist](docs/testing_checklist.md) in order. Stable manual flight precedes waypoint operation.

`verification/` contains the final reports and test logs. `MANIFEST.sha256` records every included file except the manifest itself. `tools/verify_manifest.py` verifies extracted contents. Historical sources, if included, are clearly marked **NOT_FOR_FABRICATION**; they are not the corrected revision B design. Original user files were preserved. See [provenance](docs/provenance.md).

This is a completed software/design deliverable with explicit physical and procurement gates. It is not a tested flying aircraft, an approved flight binary, or a claim that the complete aircraft can be purchased for $100.
