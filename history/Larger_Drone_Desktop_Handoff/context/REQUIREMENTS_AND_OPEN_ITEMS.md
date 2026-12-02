# Requirements and unresolved decisions

## User requirements

- Complete the existing larger drone virtually, including its custom KiCad PCB, firmware preparation, compatible parts, wiring, assembly instructions, and order files.
- Budget **approximately US$100**; the earlier $10 was corrected by the user. Exclude the 3D-printed frame and custom PCB manufacturing. Do not assume exclusions for populated component purchases, assembly fees, shipping, tools, or radio equipment without stating how each is accounted for.
- Preserve current working frame geometry and interfaces; five removable parts. Do not interfere with the micro quadcopter or another agent's live Fusion session.
- PLA, 15% infill starting point, 0.4 mm nozzle, 220 × 220 mm bed. Prior print issues concerned body forks starting above the bed and have a verified local repair.
- End with a compatible purchasing list, exact hardware, complete virtual deliverables, and honest physical-test requirements. Do not place orders on the user's behalf.

## Ask early; work independently meanwhile

1. What is already owned: motors, props, ESCs, battery, charger, receiver/transmitter, programmer, tools, and PCB population service/components? Ownership is currently **unknown**, not zero cost.
2. What should “kind of autonomous” do: stabilized manual flight, altitude hold, outdoor position hold/return, or indoor sensing/navigation? These require different hardware/software. Do not silently equate them.
3. Does the PCB manufacturing exclusion include assembly labor and components? Until clarified, show these separate from bare-board fabrication, with component cost counted in the budget.

These questions are not a reason to postpone setup, netlist audit, interface extraction, or price research. Produce scenarios if replies are delayed, with exact assumptions and a feasible minimum configuration. No confirmed battery voltage, motor model, ESC rating, prop size, radio system, or navigation sensor exists for the **larger** drone in this snapshot.

## Main integration risks to resolve

- **Motor fit:** current mount is four Ø2.2 mm cardinal holes, 9 mm opposing pitch. Verify compatible motors can provide sufficient thrust for this frame. A common 16/19 mm or M3 motor pattern will not automatically fit. If the existing mount prevents a workable combination, present the actual drawing/fit conflict before a minimal authorized change.
- **PCB/firmware:** custom STM32F405/ICM-20602 FC requires a real matching target, pin assignment, timer/DMA mapping, supported receiver interface, and testable failsafe. Repository names do not establish working autonomy.
- **Power:** external ESCs and regulated FC input. Determine actual supply limits, routing, voltage-divider headroom, USB/BEC interaction, and battery/ESC current margins.
- **Assembly:** footprint-specific procurement, exact passive units, reflow requirements, mating connector housings/pins/cables, standoffs, motor screw engagement and wire clearances.
- **Flight:** estimate printed mass from shells/infill, not 15% of solid volume. Verify loaded motor/prop thrust using published data where available. Actual mass, CG, frame flex, vibrations, battery sag, tuning, and autonomous behavior require bench/flight tests.

## Budget evidence, not a final sourcing recommendation

On 2026-10-08, DigiKey's US listing for the existing STM32F405RGT6 showed **$12.50 at quantity one and zero stock**. This is a cost/availability example only, not an instruction to buy a backordered part. Find an available authorized source and verify exact package/variant. [DigiKey listing](https://www.digikey.com/en/products/detail/stmicroelectronics/STM32F405RGT6/2754208).

$100 is a target to test through a complete BOM, not a proven total. Report PCB population, flight hardware, radio/accessories, shipping, and assembly separately; never make the total appear lower by omitting essentials.
