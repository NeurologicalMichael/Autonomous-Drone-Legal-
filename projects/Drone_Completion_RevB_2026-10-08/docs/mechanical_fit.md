# Mechanical compatibility and mass

The latest printable master STEP and five printable STLs were found in the extracted handoff and preserved unchanged. The four clean arm meshes and center mesh are watertight, and all five master STEP solids pass BRep validity checks. Hashes and independent cylinder measurements are in `verification/frame_measurements.json`.

| Measurement | Source result |
|---|---|
| Assembled frame bounds | 375.983 × 383.139 × 9 mm |
| PCB outline centerline / thickness | 43 × 47 / nominal 1.6 mm |
| PCB/frame mounting | 35 × 38 mm, four Ø2.2 mm holes, centers (±17.5, ±19) in assembly coordinates |
| Motor centers | (±164.924174, ±170.745027) mm; CAD +Y is forward |
| Motor hole pattern | Four holes on 4.5 mm radius: 9 mm **opposing** spacing and 6.364 mm adjacent spacing. It is not a 9 × 9 mm square. |
| Motor mount pad thickness | 5 mm |
| Sliced frame mass | Center 50.65 g; arms 17.04, 17.03, 17.03, 17.04 g; total 118.79 g |
| Solid-material upper estimate | About 187.4 g at PLA density 1.26 g/cm³, before hardware |

The slice uses PrusaSlicer 2.8.1, 0.2 mm layers, 0.4 mm nozzle, 0.45 mm extrusion width, four walls, six top/bottom layers and 15% gyroid; no supports/skirt/brim. It estimates material use, not the user's actual printed weight. Mass-only toolpaths were deliberately excluded from the release because they are not printer-specific ready-to-run G-code. Slice the preserved STLs for the actual printer/material; weigh the finished parts and complete aircraft.

## Stack and physical access

Register the PCB by its mounting-hole centroid, not its slightly offset outline center. The STEP export reverses KiCad Y, so the marked PCB FRONT points CAD +Y. Frame mounting face is z=4 mm. Four **8 mm** insulating spacers place the FC underside at z=12 mm and its nominal top face at z=13.6 mm. Four **15 mm** spacers above the PCB support the adapter underside at z=28.6 mm; adapter thickness is 2 mm. Use four 3 mm insulating ESC spacers above it, placing the ESC underside at z=33.6 mm.

The populated board's bounded assembly is x −21.5..21.5, y −24.2..23.0, z 12..18.795 mm. This includes official KiCad component models, an oversized 9 × 8 × 4.5 mm USB envelope and a 6.5 × 6.85 × 5.2 mm Harwin header envelope accounting for drawing tolerances. It leaves **9.805 mm** beneath the upper adapter. Four M2 × 40 shaft/head envelopes clear the populated PCB. Detailed connector mating-shell geometry and screw threads are not represented.

The ESC adapter preserves the original 35 × 38 mounting pattern and adds only a separate accessory part with 20 × 20 / Ø3.2 mm ESC holes. Listings disagree on the EM40A's M2/M3 mounting hardware and weight: use the received revision's measured holes; use insulating M2 bushings if appropriate. Do not enlarge the original frame holes to resolve a seller ambiguity.

Battery bounded at 32 × 61 × 31 mm on the front body (y 34.5..95.5). Receiver bounded at 28 × 50 × 17 mm on the left (x −55.5..−27.5). GPS bounded at 12 × 17 × 5 mm on the rear (y −77.5..−60.5), with antenna upward and compass away from power wiring. A 10 × 31 × 8 mm rear USB cable access box clears the frame, adapter, battery and ESC. Upward GH/SWD harnesses must bend into the space beneath z=28.6 mm and exit sideways without crossing screw shafts. Keep a removable upper stack to access calibration/debug connectors; strain-relieve every harness.

`verification/populated_fit.json` records BRep intersections between the actual frame, populated-board model and bounded payloads; all checked overlaps are zero within 0.001 mm³ tolerance. This is **PASS_FOR_STATED_CAD_ENVELOPES**, not a physical fit certification. Cables, shrinkage, foam, straps, actual component revisions and clamp loads require dry fitting.

The final report also checks insulating spacer bodies against the populated PCB and allocates J1/J3/J4/J6/J8/J9 upward-mating/side-bend cable corridors at z=19..27 mm. These clear all checked payload/frame envelopes and leave 1.6 mm under the adapter. They constrain the choice and routing of actual plugs/cables; they are not exact vendor mating-cable models. Keep bolt shafts out of those bend paths and physically confirm plug height/bend radius.

The candidate motor's advertised mounting pattern could not be confirmed from a dimensioned primary drawing. Before purchase, obtain confirmation of **9 mm opposing M2 spacing**; before assembly, measure the actual motor and its allowed screw penetration. M2 × 7 through a 5 mm pad yields nominal 2 mm thread engagement, but is only a candidate length until the motor's maximum insertion is verified. Never allow screws into winding space.

## Propulsion mass check

Planning flying mass is 356.61 g: frame 118.79, adapter 5, motors 34.8, props 6.32, XT60 battery 106.8, ESC 18.3, FC 12, receiver 15, GPS 2.6, buck 1, fasteners/wiring/straps 35 g. Unmeasured entries are explicit allowances. A nearly solid 187.4 g frame increases that estimate to about 425.2 g. Target actual AUW **≤450 g**.

The manufacturer reports 256.5 g per EX1404 2750KV motor on 4S nominal 14.8 V with a Gemfan 4024 two-blade prop at 5.2 A. Four give 1,026 g nominal reference thrust: 2.88× the estimated AUW or 2.28× at 450 g. The selected Hurricane 4024 may differ from the exact bench prop geometry. Voltage sag, air density, actual props and long printed-arm vibration can reduce usable thrust. Require measured total static thrust at least twice measured AUW before flight testing. Do not infer a guaranteed flight duration from a static table. [Happymodel bench data](https://www.happymodel.cn/index.php/2021/01/07/happymodel-ex1404-kv2750-kv3500-kv4800-brushless-motor/).

There is no validated stiffness, fatigue or resonance model for the user's material/print. Check arm deflection, joints, motor-pad strength and vibration under restrained testing. The five existing frame mounting interfaces are preserved throughout this package.
