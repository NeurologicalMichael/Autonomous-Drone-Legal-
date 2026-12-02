# Larger five-part drone — body-joint print repair

2026-10-07. Source: the saved **Drone_Modular_175x_Clean_Joints_MASTER**, cloud lineage `urn:adsk.wipprod:dm.lineage:hIM289T5RRShnJDOf3Lpcg`. This is the larger 1.75× frame, not the Micro Ducted Inspection Quadcopter.

The original F3D, STEP, five print STLs and associated records were copied to the adjacent `baseline` directory before geometry work. `Backup_Manifest.json` records their SHA-256 hashes. Work was performed on isolated STEP copies. No Fusion MCP, active-document, save, switch, import or viewport command was sent to the existing Fusion session. A separate controllable Fusion session could not be established: Computer Use blocked the Terminal launch. Consequently the updated CAD is a **Fusion-importable STEP assembly**, not an edited native F3D with its original feature history. The original native model and parameters remain in the backup. Unsaved changes in the other live Fusion session were not inspected.

## Why the body fails and the arm succeeds

The existing body print file is oriented electronics deck down. That deck's native Z=4 mm is the build plate. The fork fingers stop at native Z=3 mm, so all eight fingers begin at **print Z=1 mm**, unsupported for the first five 0.2 mm layers. Extrusion must start in air along narrow cantilevered fingers. The stringy, incomplete fingers in the photos match this geometry. The arm file instead puts its flat underside on the plate, directly supporting its joint from layer one.

The screw holes already contain 45° roof reliefs. Changing their diameter or adding indiscriminate supports would not address the missing foundation under the body fingers. The original assembly instructions required local support under these raised fork tops; this repair removes that need at the attachment areas.

## Repair and preserved interfaces

Each fork's existing upper cross-section was extended to the deck's native Z=4 mm plane, creating permanent, compact landing faces. The addition follows the source fork outline and entry relief. It begins behind the fork at radial 49 mm and continues through the fork at radial 55.4–75.4 mm. Local fork height increases from 8 to 9 mm; the frame's existing maximum height remains 9 mm. The holes, keys, slot, bearing faces and arm tongues below native Z=2.39 mm are unchanged.

The audit also found four smaller root ledges that previously started above the plate. Three projected approximately 3.85 mm beyond the preceding layer; a fourth, only 0.545 mm² in area, still projected about 1.4 mm. Their exact footprints were extended to the same bed plane. No separate supports or extra assembly parts were introduced.

Total added solid volume is **1,126.46 mm³**, approximately **1.40 g of PLA** at 1.24 g/cm³. The actual printed increase depends on the slicer's shell and infill treatment. The existing top ligament above each bore crown increases by 1 mm. Original load paths and keyed engagement remain; no material was removed.

| Dimension/interface | Original | Revised |
|---|---:|---:|
| Assembled width × length × maximum height | 375.9834 × 383.1395 × 9 mm | Unchanged |
| Center print envelope | 115.1961 × 208 × 9 mm | Unchanged |
| Each arm print envelope | 198.8047 × 33.5749 × 8 mm | Unchanged, within STL rounding |
| Main arm width | 16 mm | Unchanged |
| Body fork local height | 8 mm | 9 mm |
| Finger's initial height above bed | 1 mm | 0 mm |
| M3 bore circular core | Ø3.4 mm, roof relief retained | Unchanged |
| Two bolt centers per joint | Radial 60.4 / 70.4 mm; 10 mm spacing | Unchanged |
| Bolt axis height in assembly | Native Z=−1 mm | Unchanged |
| Clamping span / screw grip | 14.5 mm | Unchanged |
| Slot / tongue width | 9.3 / 8.9 mm | Unchanged; 0.2 mm clearance per side |
| PCB pattern | 35 × 38 mm, Ø2.2 mm holes | Unchanged |
| Motor pads and bolt patterns | Existing baseline | Unchanged |

All four arm print files are byte-for-byte copies of the successful baseline files. Motor positions, assembled arm angles and complete motor pads are therefore preserved. The center electronics region is unchanged. The STEP master contains five named, aligned solid parts, in assembly coordinates.

## Existing hardware still fits

Two sets per arm, eight sets total:

| Item | Specification | Quantity |
|---|---|---:|
| Screw | M3 × **0.5 mm pitch** × **20 mm under-head length**, button-head socket; head ≤Ø5.7 × 1.65 mm | 8 |
| Nut | Matching **M3 × 0.5 nyloc**, 5.5 mm across flats, height ≤4 mm | 8 |
| Washer | Ø3.2 ID × Ø7 OD × 0.5 mm thick | 8 |

The unchanged 14.5 mm grip, 0.5 mm washer and 4 mm nut use 19 mm of screw length, leaving approximately 1 mm beyond the nut. The nylon locking section must be fully engaged. Place one washer under each screw head. No additional fasteners, inserts or attachment pieces are required. This verifies the hardware specified in the baseline CAD; check purchased hardware against these dimensions.

Seat the keyed tongues and shoulders before installing the bolts. The keys and close-fitting bearing surfaces locate the arms and transfer shear/twist; the screws clamp the joint. Tighten the two screws alternately until seated without squeezing or cracking the PLA. Existing screw, nut and driver access directions remain clear.

## Printing

Use the supplied STLs in **millimeters, 100% scale**. Their print orientations and Z=0 grounding are already set. The repaired center is electronics deck down; the arms retain their successful flat-underside-down orientation. Do not auto-orient the center onto its opposite face.

Retain the previous PLA settings: 0.4 mm nozzle, 0.2 mm layers, 4 walls, 6 top/bottom layers and 15% gyroid. Use local modifiers at the attachment regions for 6 walls and solid infill, as previously specified. Use a 3–5 mm brim if needed. With a 5 mm brim the center occupies 218 mm of a 220 mm bed; keep purge lines or other objects outside that envelope.

Generated supports under the corrected fork fingers are unnecessary. Inspect the slicer preview with supports off: **all eight fingers and all four root landing faces must have a first-layer footprint**. Keep supports out of the keyed slots and screw holes. The existing 45° hole roofs should build progressively. Slicer behavior, filament calibration and dimensional fit still require a physical check.

Only the center needs reprinting; the existing successful arms can be reused. Remove brim and any first-layer lip from mating edges, then test one joint using the existing hardware before assembling all four. Avoid enlarging the keyed slots or relocating holes to compensate for poor printing. Verify snug key engagement, shoulder seating and full nut engagement.

## Re-audit results and limits

| Status | Result |
|---|---|
| PASS | All five revised/exported parts are valid single solids; every print STL is one closed connected mesh with zero boundary/nonmanifold edges, inconsistent winding or degenerate triangles. |
| PASS | All eight bolt axes remain aligned. All 40 screw/head/washer/nut/driver envelope checks have zero intersections with the assembly. |
| PASS | No part-to-part solid collisions; all four arms, keys and protected joint geometry remain unchanged. |
| PASS | All eight fingers have bed contact; the four previously elevated horizontal ledges are gone. Remaining horizontal-face numerical artifacts are below 0.00003 mm². This is a geometry check, not a slicer run. |
| PASS | All five parts fit 220 × 220 mm, including a 5 mm brim. Overall dimensions and electronics mounting geometry remain unchanged. |
| CHANGE | Local fork tops and four root landings were extended to the bed plane because their previous first material was unsupported. Added PLA is approximately 1.40 g. |
| MUST TEST | Actual PLA fit, clamp behavior and stiffness under representative arm bending/twisting loads. CAD checks do not establish crash strength, fatigue life or flightworthiness. |
| MUST TEST | Clearances to unspecified populated electronics, battery and wiring. Their exact envelopes are absent; preserved mounting geometry is verified, but unknown physical parts are not certified. |

`CAD_Verification.json` contains the exact-solid checks. `Mesh_Verification.json` contains each print mesh and bed envelope. `Remaining_Ledge_Check.json` records the remaining root-ledge sampling. `STEP_Export_Verification.json` checks the named STEP assembly after reimport into the standalone CAD kernel; its volume tolerance is 0.1 mm³ and overall dimension tolerance 0.001 mm. `Source_Preservation_Verification.json` verifies unchanged source and backup hashes.

## Printable files

1. `Center_Body_175x_Print_Fix.stl` — corrected body; reprint this.
2. `Front_Left_Arm_175x_Clean.stl` — unchanged.
3. `Front_Right_Arm_175x_Clean.stl` — unchanged.
4. `Rear_Left_Arm_175x_Clean.stl` — unchanged.
5. `Rear_Right_Arm_175x_Clean.stl` — unchanged.

`Drone_Modular_175x_Printable_Joints_MASTER.step` is the assembled CAD master. `Center_Body_175x_Print_Fix.step` is the individual corrected center. Do not print the assembly-coordinate analysis mesh or the separate CAD repair-tool solids kept outside the print package.
