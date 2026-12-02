# Drone open wired assembly — 14 October 2026

Open `viewer/index.html` for the local 3D model, component inspection, wire
visibility and exploded view. Open `docs/PRINT_AND_PURCHASE_LIST.html` for the
ten-file print list, all purchase/retention quantities, links and budget.

This revision removes the upper canopy, its four screws and carrier ears. It
adds 44 illustrative wire/antenna routes, conventional component/material colors,
battery straps and ties. Receiver moves 8 mm left and the camera-only BEC 14 mm
right to permit retention without cutting the frame. Receiver tie channels are
in the new carrier only. All five frame STLs and the ESC adapter are byte-identical
to their corrected baselines; all motor centers and the existing PCB pattern stay.

Deliverables: colored named STEP, component STEP/meshes, 10 print-oriented watertight
STLs (13 pieces), editable Blender, 7 renders including uncropped explosion, GLB,
offline self-contained viewer, exact-MPN FC BOM, purchasing/print CSVs and audits.
There is no newly generated native Fusion F3D in this revision. The unchanged
original native archive remains in the preserved source folder. STEP is editable
in Fusion but does not recreate the native feature history. New-part operations
and named parameters are supplied in `cad/parametric_part_plan.json`.

New accessory mass: 23.19 g solid PETG estimate at 1.27 g/cm³; actual printed
weight unknown. Existing five-part frame estimate 118.79 g PLA. Ten STLs pass
watertight, consistent-winding, single-component and mm orientation checks.
See `verification/open_wired_audit.json` for the actual nominal clearance scope.

Selected modules/charger: $260.36; complete planning estimate: $544.36,
including unquoted PCB/assembly, accessories, filament, shipping and tax reserves.
This exceeds the $100 budget by $444.36. Access to tools is additional if
not already available. Actual spending: $0. Nothing was ordered or published.

Incoming battery/ESC/BEC/camera revisions, camera flex/heat sink, fastener thread
depth, actual printed mass/fit, strain relief, thermal/RF behavior and physical
board/flight tests remain required. The custom PCB is unbuilt. No flight-ready
claim is made. Historical `current_revision_UNSAFE` PCB sources must not be used.

Baseline: `Drone_Assembly_Casing_2026-10-14` review checkpoint, itself based on
the corrected 8 October RevB sources and larger 175x printable-joint master. Originals
and the earlier review ZIP remain unchanged. No hardware was scaled to fit;
presentation uses only the mandatory mm→m unit conversion.

PrusaSlicer accessory-set estimate: 23.66 g PETG, supports off; actual printed mass is unmeasured.

The rear GPS saddle remains to raise the exposed antenna above electronics. The battery block depicts the intended pack envelope and is not a print part. The old frame fork landing faces are print foundations, not landing gear.
