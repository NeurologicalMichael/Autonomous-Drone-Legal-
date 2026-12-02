# Autonomous drone projects

Start with the corrected flight controller, the newer wired airframe package, or the PCB lesson below. Recovered on December 2, 2026.

## Learn the PCB

[Open Google Slides](https://docs.google.com/presentation/d/1wZV7grnRShxz8ou_pwXBzUm2GC9Ne5x7OAGA1y9GhqQ/edit) · [Download the 35-slide PDF](learning/pcb-course/Understanding_Your_Drone_PCB.pdf) · [Read the lesson on GitHub](learning/pcb-course/LESSON.md)

The lesson uses genuine KiCad PCB and schematic screenshots and explains parts, decoupling capacitors, supply paths, sensors and placement tradeoffs without heavy math.

## Current project snapshots

| Project | Contents |
| --- | --- |
| [Corrected controller, October 8 RevB](projects/Drone_Completion_RevB_2026-10-08/) | KiCad sources and libraries, manufacturing exports, BOM, INAV source, bench firmware and verification records |
| [Wired airframe and CAD, October 14](projects/Drone_Open_Wired_2026-10-14/) | STEP, Blender, print STLs, wiring, parts lists and offline assembly viewer |
| [Drone Vision, Documents version](projects/Drone_Vision_Documents/) | Vision app, telemetry, tests, scripts and model weights |
| [Drone Vision, OneDrive version](projects/Drone_Vision_OneDrive/) | Separately preserved version with differing source and configuration |

[Download original release ZIPs and backups](https://github.com/NeurologicalMichael/Autonomous-Drone-Legal-/releases/tag/recovered-2026-12-02)

## Earlier work

[Historical projects](history/) preserve the original controller and V2, handoff CAD, practice boards, early KiCad workspace and loose engineering exports. The flat KiCad and fabrication files at the repository root are the older September snapshot retained from the existing repository. Use the corrected RevB folder above for the version taught in the lesson.

Historical `current_revision_UNSAFE` and `NOT_FOR_FABRICATION` labels retain their meaning. The supplied records describe an unbuilt, physically untested controller and arming-locked bench firmware. Recovery and upload do not establish flight readiness.

## Open on another computer

Clone or download this repository. Open `projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pro` in KiCad. Keep the adjacent project libraries with it. Download the PDF or open Google Slides for the lesson.

Original project snapshots and license files are preserved. [Publication inventory](recovery/PUBLISHED_FILES.json) lists the added project files and hashes. Local editor state, lock/cache files, saved private conversations and temporary connector/build responses are omitted. The large original release archives are attached to the linked release rather than stored as Git blobs.
