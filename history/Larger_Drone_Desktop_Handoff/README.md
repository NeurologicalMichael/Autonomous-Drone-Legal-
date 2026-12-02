# Larger drone desktop handoff — 2026-10-08

Extract this entire folder, give the desktop agent access to it, and paste **START_HERE_PROMPT.md**. The corrected budget is **US$100**, excluding the printed frame and custom PCB manufacturing. No parts were ordered and no MCP installation or PCB redesign was performed while making this handoff.

This package contains the existing KiCad PCB and schematic, current repaired STEP assembly, five printable STLs, older native Fusion backup, historical PCB documentation, locked dimensions, print audit evidence, and procurement seeds. It concerns the **larger 1.75× modular drone**, not the micro ducted quadcopter.

## File priority

1. `START_HERE_PROMPT.md`: instructions for the receiving agent.
2. `mechanical/Drone_Modular_175x_Printable_Joints_MASTER.step`: current assembled geometry.
3. The five top-level `mechanical/*.stl`: current print-oriented parts; do not auto-rotate.
4. `electronics/source_snapshot/*.kicad_pcb` and `*.kicad_sch`: existing editable PCB starting point; compare with GitHub before choosing a working revision.
5. `mechanical/native_backup/*.f3d`: original native history **before the latest body-joint repair**, not the repaired master.
6. `context/`: project facts, conflicts, setup instructions, and open questions.

Run `python verify_bundle.py` to check SHA-256 integrity. Paths in these new instructions are relative to the extracted folder for portability. Historical source documents may contain Mac paths that do not exist on the receiving desktop.

## Limits of this snapshot

The original PCB is populated in CAD but not newly electrically validated. Existing fabrication files and reports are historical reference only. A `.kicad_pro` was not found with the packaged PCB. The current STEP is importable into Fusion but does not carry the original parametric feature history. Printability checks do not establish strength or flight capability. Parts ownership, propulsion, radio, navigation requirements, and a working firmware target are not confirmed.

The optional audit 3MF is a **Bambu P1S reference**, not a production printer profile. Open/import the five STLs and select your own printer. Do not print archived toolpaths without re-slicing.
