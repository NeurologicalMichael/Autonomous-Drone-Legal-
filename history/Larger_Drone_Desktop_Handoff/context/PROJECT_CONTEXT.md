# Project context and completed mechanical work

The user is building a larger drone inspired by Neros for a personal engineering/portfolio project. This project's frame is separate from the Micro Ducted Inspection Quadcopter mentioned elsewhere in the chat. Preserve the larger frame's appearance and interfaces; no broad redesign was requested.

## History relevant to this handoff

- The original `Drone_Practice Clean Build` became a removable five-part frame: center body and front-left, front-right, rear-left, rear-right arms. Keyed fork/tongue interfaces transfer positioning, shear, and twisting loads; two M3 bolts clamp each joint.
- The frame footprint was enlarged approximately 1.75× without scaling purchased hardware. Motors/pads moved outward; motor/PCB mount patterns, joint hardware, and hardware-sized clearances stayed constant. Main shaft thickness became 7 mm rather than a blind 1.75× thickness increase.
- Main arm width was subsequently increased to 16 mm, centered on each connector, with continuous root and motor-pad transitions. The actual motor pads stayed unchanged. Old/new width evidence is included in `reports/history/`.
- The user printed the arms successfully. Body-side fork fingers failed because they began 1 mm above the deck-down build plate. Local landing faces and four root ledges were filled to the build plane; fork height changed locally from 8 to 9 mm. Arm files were not changed.
- The repair added 1,126.46 mm³, about 1.40 g of solid PLA at 1.24 g/cm³. No hole, key, clamping span, motor pad, or PCB interface changed. Five valid assembled solids have no overlapping volume.
- Work on the latest repair was isolated/offline. No commands modified, switched, saved, or inspected the other agent's live Fusion document. A safe separate controllable Fusion session was not established. Therefore the repaired assembly is STEP; the F3D in this bundle predates that repair.

## Current mechanical authority

`mechanical/Drone_Modular_175x_Printable_Joints_MASTER.step` is the repaired five-solid assembly. Its assembled envelope is **375.9834 × 383.1395 × 9 mm**. Motor centers are at **(±164.9241739351, ±170.7450271328) mm**, giving adjacent spacing **329.8483 × 341.4901 mm**. The “1.75×” label describes the frame enlargement, not an exact 1.75 multiplier on each hardware or motor-spacing dimension.

Source native name: `Drone_Modular_175x_Clean_Joints_MASTER`. Saved Fusion cloud lineage: `urn:adsk.wipprod:dm.lineage:hIM289T5RRShnJDOf3Lpcg`. Do not activate this in a shared live Fusion session just to inspect it; use isolated file copies.

`Locked_Interfaces.json` supplies dimensions. The imported STEP assembly uses native assembly coordinates; printable STLs are independently rotated and placed at Z=0. Their coordinate frames are different. Reassemble with the STEP or recorded transforms, not by placing all print STLs at identical origins.

## Printing and the actual slice audit

- Assumed consumer bed: 220 × 220 mm, 0.4 mm nozzle. Body print envelope 115.1961 × 208 × 9 mm; each arm 198.8047 × 33.5749 × 8 mm. A 5 mm body brim occupies 218 mm along the longest dimension.
- Body: electronics deck face down. Arms: supplied flat underside down. Preserve STL orientations and disable automatic rotation. A 45° automatic rotation of the body can exceed a 220 mm square bed.
- Starting material/settings: standard PLA, 0.2 mm layers, four walls, six top/bottom layers, 15% gyroid. Use local joint modifiers for extra walls/solid material as warranted. Avoid excessive screw tightening in PLA.
- The latest Bambu slice was audited across 45 layers, supports off. All eight fork fingers have literal Z=0 contact, about 51.15 mm² each, and no disconnected/floating STL section components in the four joint regions. All eight nominal Ø3.4 mm bores remain aligned with the arms; conservative emitted-bead clearance was at least 3.2606 mm.
- Small existing rounded-edge overhangs and normal bridges remain. Raw toolpath screening includes very small boundary/bead artifacts; no physical deposition guarantee was made. The reference used P1S settings and is not a universally valid printer job.

No load test, validated FEA, measured AUW/CG, thrust test, flight tune, or autonomous flight has been established for this larger frame. Solid CAD volume is not printed mass at 15% infill. Use fresh slicer estimates, weighed parts, published thrust data, and physical tests.

## Files deliberately excluded

Unrelated micro quadcopter project documents, its 1103/AIO/Orange Pi selections, other agent software, large dependency runtimes, and machine-specific production G-code were not copied. The four included user photos show the larger frame's failed body joints and successful arm holes, before repair.
