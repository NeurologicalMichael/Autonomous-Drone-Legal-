# Understanding your drone PCB

[Open the editable Google Slides presentation](https://docs.google.com/presentation/d/1wZV7grnRShxz8ou_pwXBzUm2GC9Ne5x7OAGA1y9GhqQ/edit)

[Download the complete 35-slide PDF](Understanding_Your_Drone_PCB.pdf) · [Read the lesson here](LESSON.md) · [Browse slide images](slides/)

The course explains component functions, schematic nets, power, decoupling capacitors, processor supplies, sensors, connectors and placement tradeoffs with minimal math. It follows the corrected October 8 RevB design.

## Genuine KiCad screenshots

`kicad-captures/` contains ten original full-window captures from KiCad 10.0, plus crop coordinates and the crops used in the presentation. The PCB and schematic were opened from the corrected RevB package. Visibility settings were adjusted to make routes easier to see; no components or copper were redrawn.

Start with slides 8–14 for capacitors, 17–18 for sensors, 22 for USB, and 34–35 for the KiCad window and real regulator schematic.

The editable deck is in the owner's Google Drive. Use the same Google account that owns it when opening on another computer. The PDF and PNGs here can be read directly from GitHub.

## Source materials

- [Corrected KiCad project and local libraries](../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/)
- [RevB BOM](../../projects/Drone_Completion_RevB_2026-10-08/manufacturing/BOM_components.csv)
- [RevB design review](../../projects/Drone_Completion_RevB_2026-10-08/docs/board_review.md)
- [Interactive PCB explorer](../pcb-explorer.html) — download and open locally in a browser.

`source/` preserves the original lesson-building scripts and illustrations for provenance. Those scripts use this machine's original runtime paths and build the initial 33-slide conceptual deck. Later native Google Slides updates added the actual screenshots and two slides; the linked deck, PDF and `slides/` images are the final 35-slide version.

The source records describe an unbuilt, physically untested board. Placement explanations are engineering interpretations of the files, not measured validation.
