# Existing PCB: facts, historical claims, and conflicts

The source snapshot comes from local project resources for **https://github.com/NeurologicalMichael/Autonomous-Drone-Legal-**. It is not proof of the repository's newest revision; compare upstream files and record a commit before editing.

## Directly inspected source

- Board: `Finished Autonomous Drone PCB.kicad_pcb`; generator KiCad 10.0, format 20260206, 456 track segments, 61 vias, one zone. Schematic: matching basename; generator 10.0, format 20260306. Use a compatible KiCad version.
- There are 29 electrical footprints and four mechanical mounting holes. A matching `.kicad_pro` was not present in these resources.
- Edge.Cuts rectangle runs **(106,78) to (149,125) mm**: 43 × 47 mm. Thickness is 1.6 mm.
- Mount centers: H1 (110,82), H2 (145,82), H3 (110,120), H4 (145,120) mm. Four Ø2.2 mm NPTH holes, 35 × 38 mm spacing. CAD frame holes are (±17.5,±19) mm. Align by these centers rather than a guessed board origin.
- Hole centroid is (127.5,101) mm, while board geometric center is (127.5,101.5) mm. Board center is therefore offset 0.5 mm in board Y from the hole centroid. Earlier CAD checks used different bare-board placement offsets; independently register the actual holes when generating the populated assembly.

## Part numbers claimed by the historical handoff; verify before procurement

| Ref | Proposed part | Existing footprint |
|---|---|---|
| U1 | STM32F405RGT6 | LQFP-64, 10 × 10 mm, 0.5 mm pitch |
| U2 | TDK ICM-20602 | LGA-16, 3 × 3 mm, 0.5 mm pitch |
| U3 | TPS7A2033PDQNR | TI X2SON-4, 1 × 1 mm, 0.65 mm pitch |
| Y1 | Abracon ABM8W-12.0000MHZ-8-D1X-T3 | Crystal 3225, four pads |
| J7 | Amphenol 10103594-0001LF | Horizontal Micro-USB-B |
| J3/J4/J5/J6 | JST GH BM05/BM04/BM02/BM03, GHS-TBT | 1.25 mm pitch, vertical; verify ordering suffix |
| J1 | ARM-style 10-pin SWD header | 1.27 mm, 2 × 5 SMD |

`electronics/Part_Inventory_Seed.csv` lists every reference and footprint. It intentionally has unverified procurement/price fields. R4's literal value is `1`, but the handoff calls it 1 kΩ. C2/C3 are `2.2` (claimed 2.2 µF VCAP). C9/C10 are `8.2` (claimed 8.2 pF crystal loads). Resolve units in the schematic/BOM and verify electrical suitability.

## Historical net map: independently verify against the current netlist

- USB: PA11 D−, PA12 D+.
- IMU SPI: PA5 SCK, PA6 MISO, PA7 MOSI, PA4 CS, PC4 interrupt.
- Motor signals: PB4/PB5/PB0/PB1 for MOTOR1/2/3/4; confirm timer/DMA mapping and ESC protocol support.
- Battery measurement: raw battery → 47 kΩ → sense → 10 kΩ → ground, 100 nF filter, PC0 input.
- STM32 VBAT is claimed tied to 3.3 V; BAT_RAW is a separate measurement net.
- J3 is four ESC control outputs plus ground, not a motor power connector. J4 is a proposed GPS UART/power connector. J5 is regulated 5 V input. J6 is a power/battery-sense interface; exact pin order and permitted voltages need review.

This is a custom FC, not an AIO with four power ESCs. Raw battery power goes to external ESCs. Regulated FC power, USB isolation/backfeed, regulator absolute maxima, analog input limits, receiver access, and signal return paths need explicit verification. No existing custom firmware target is certified by this bundle.

## Why old “finished” claims cannot be accepted

1. `Manufacturing_Handoff.txt` describes about 35 × 35 mm. Actual PCB is **43 × 47 mm** with **35 × 38 mm** mounts. Preserve actual source dimensions.
2. `ERC.rpt`, dated 2026-09-09, reports zero errors but **eight warnings**, including unconnected wire endpoints and off-grid connectivity. Inspect circuit intent; do not waive them as cosmetic.
3. `DRC.rpt`, dated 2026-08-23, names **Drone Practice.kicad_pcb**, not the bundled board. Its **22 warnings** include two dangling GND tracks; it reports zero unconnected pads. It is neither fresh nor exclusively silkscreen warnings.
4. Historical handoff says zero electrical errors/unrouted with only silk warnings. Re-run current checks rather than repeating that claim. Inspect excluded rules/local severity overrides.
5. `Finished_Autonomous_Drone_PCB_Fab.zip`, drill/placement files, and the PDF are historical artifacts. Regenerate them from the final audited working project. They are **not approved order files**.

The LGA IMU and 1 mm regulator require suitable assembly capabilities. Confirm reflow/service availability and its costs. A functioning PCB, compatible external hardware, and verified flight firmware are all needed; connectivity checks alone do not establish flight readiness.
