# Cleaned 1.75× five-part drone

2026-10-03. The current enlarged Fusion document was archived to `Before_Cleanup_Backup.f3d` before duplication. Only `Drone_Modular_175x_Clean_Joints_MASTER` was edited. Source geometry, feature history and modification state were checked against the saved fingerprint and remain unchanged.

## Geometry cleanup

All four shafts now have a 16.00 mm wide central section, symmetric at ±8 mm about the existing keyed connector axis. The old tapered shaft was 10.8346 mm wide at the matching radial station of 150 mm from the frame origin. The straight 16 mm section extends from radial 96 to 190 mm. Cubic curves with tangent continuity transition from the unchanged 14.5 mm joint shoulder to the wider shaft, and then into the exact existing motor-pad neck. Smooth top ramps change the root height of 8 mm to the main shaft's existing 7 mm and the motor platform's existing 5 mm. The underside stays flat.

The center root transitions from the existing 18.85 mm carrier into the 14.5 mm fork. Copied T-shaped deck wings, upper deck slivers above the fork, off-axis lower shaft stock and abrupt collar-height steps were removed or replaced. The outer lower skirt was tapered back into the body. Upper stem edges have R0.4 fillets, the body/deck intersections R0.6 blends where present, and all four lower carrier corners R1.0 fillets. Functional keys, insertion shoulders, bolt bores, clamping/bearing faces and screw access remain.

The overall frame remains 375.9834 mm wide × 383.1395 mm long × 9 mm maximum height. Motor centers, complete motor pads and bolt patterns, PCB holes and mounting deck, and all functional M3 joint geometry are unchanged. Five removable parts remain. Seams/gaps along the fork are intentional assembly clearances, not cracks. Boundary lines at smooth tapers are CAD face divisions.

## Files

- `Drone_Modular_175x_Clean_Joints_MASTER.f3d`: Fusion master with all five aligned components and retained history.
- `Drone_Modular_175x_Clean_Joints_MASTER.step`: five assembled solid parts.
- `Center_Body_175x_Clean.stl`
- `Front_Left_Arm_175x_Clean.stl`
- `Front_Right_Arm_175x_Clean.stl`
- `Rear_Left_Arm_175x_Clean.stl`
- `Rear_Right_Arm_175x_Clean.stl`

Front is +Y, right is +X, following the previous export convention. STLs are millimeters, already oriented and grounded for printing; use 100% scale. No printer settings or G-code are embedded. Arm print envelopes are 198.805 × 33.575 × 8 mm; center is 115.196 × 208 × 9 mm. Every part fits a 220 × 220 mm bed, including a 5 mm brim per side. Center plus brim occupies 218 mm of bed length.

## Printing and assembly

Keep the previous PLA profile: 0.4 mm nozzle, 0.2 mm layers, 4 walls, 6 top/bottom layers, 15% gyroid infill. Keep local joint modifiers at 6 walls and 100% infill. Arms print flat underside down, length along printer X. Center is preoriented electronics deck down; local build-plate supports remain necessary under elevated fork tops and rounded edges as indicated by slicer preview. Keep supports out of key grooves and M3 holes. Start with the previously used 3 dense support interface layers and 0.2 mm contact gap; verify the preview and first layer. Leave purge lines clear of the center's 218 mm brim envelope.

The existing hardware remains two sets per arm: eight M3 × 0.5 × 20 mm button-head screws, eight matching M3 × 0.5 nyloc nuts (5.5 mm AF, at most 4 mm high), and eight 3.2 ID × 7 OD × 0.5 mm washers. Joint grip remains 14.5 mm and nominal screw protrusion remains about 1 mm. Insert tongues into forks with the keys engaged, seat the shoulders, then tighten the two screws alternately without crushing PLA. Heads face away from the center deck; nuts face inward. Test one printed arm/center connection before completing the other arms.

## Verification scope

`CAD_Verification.json`: source unchanged; five single-lump solids; zero pairwise overlaps; four complete motor pads identical by bidirectional volume difference; PCB hole coordinates/diameters unchanged; center electronics region unchanged; eight functional keyed/M3 interface regions identical; eight aligned M3 axes; 32 clear hardware envelopes; 20 shaft-width/centerline samples at exactly ±8 mm; all component features healthy; all parts fit the bed.

The documented 43 × 47 × 1.6 mm bare PCB clears the unchanged mounting deck in both 180° orientations. Complete populated electronics, motor, ESC, battery and wiring envelopes remain unspecified in project resources; installed clearances cannot be certified beyond preserved interfaces and the bare-board check.

`Mesh_Verification.json`: every STL has zero boundary/nonmanifold edges, inconsistent winding or degenerate faces, and one connected positively oriented mesh. CAD/mesh volume differences are below 0.001 cm³. Floating-point coordinates within 1e-10 mm of zero were normalized during print orientation; no holes were filled and no dimensional repair was applied.

Native Fusion screenshots include the full top/bottom/isometric assembly, a joint close-up and top/bottom/side/isometric views of each of the four joints. This work is a geometry cleanup only; no structural load, fatigue, impact or flight analysis has been performed.
