# PCB lesson notes

[Open Google Slides](https://docs.google.com/presentation/d/1wZV7grnRShxz8ou_pwXBzUm2GC9Ne5x7OAGA1y9GhqQ/edit) · [Download the final PDF](Understanding_Your_Drone_PCB.pdf)

These notes accompany the 35-slide presentation. Screenshots in the final PDF and slide images come directly from KiCad.

## 1. Understanding your drone PCB

![Slide 1](slides/slide-01.png)

```text
Visual evidence: The cover now contains a genuine cropped KiCad PCB Editor screenshot of the corrected October 8 RevB project, captured on 2026-12-02. Original: 02-pcb-routing.jpg.

Notes
This course follows the corrected October 8 RevB design. Treat the component labels as a map you can use in KiCad.
Read the main slides first. Use the reference slides when you want to identify a particular capacitor or connector.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_sch
```

## 2. The learning path

![Slide 2](slides/slide-02.png)

```text
Notes
The sequence starts with the whole board, then follows power and individual circuits. No calculations are required.
```

## 3. What the flight controller does

![Slide 3](slides/slide-03.png)

```text
Notes
The processor combines measurements and commands, then calculates signals for the ESCs. The ESCs deliver motor power.
The PCB does not contain the motor power stage. A failure in sensing or supply stability can still affect the commands it sends.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
```

## 4. The schematic and PCB describe one circuit

![Slide 4](slides/slide-04.png)

```text
Visual evidence: actual KiCad screenshot of corrected RevB power region, captured 2026-12-02. Screenshot cropped without redrawing components or copper. Full originals and crop manifest are saved in learning/pcb-course/kicad-captures.

Notes
A schematic prioritizes electrical relationships. The PCB must also satisfy physical access, routing, manufacturing and mechanical constraints.
This simplified schematic reproduces C13 between 3V3 and GND. The board view shows where that connection lives.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_sch
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb
```

## 5. Read the reference, value and net name

![Slide 5](slides/slide-05.png)

```text
Notes
Reference numbers identify components. Missing numbers such as R6 and R7 do not by themselves mean parts are absent from the assembly.
A net label defines a connection. Matching labels connect electrically even when no long wire appears on the sheet.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_sch
../../projects/Drone_Completion_RevB_2026-10-08/manufacturing/BOM_components.csv
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
```

## 6. Copper carries both the signal and its return

![Slide 6](slides/slide-06.png)

```text
Notes
A pad is a solderable terminal. A trace is a narrow copper path. A plated via joins copper layers.
The adjacent In1.Cu ground plane provides a return path beneath top-layer signals. A ground label alone does not establish a short physical return.
The drawing is conceptual. Layer spacing is exaggerated and does not represent manufacturing thickness.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb
../../projects/Drone_Completion_RevB_2026-10-08/docs/board_review.md
```

## 7. Keep the three power names separate

![Slide 7](slides/slide-07.png)

```text
Notes
External 5V_IN feeds the LDO. The LDO supplies 3V3. BAT_RAW reaches only the sensing divider in this design.
J5 and J6 share the 5V_IN rail. They do not provide independent isolated supplies. USB VBUS does not feed that rail.
The MCU pin named VBAT is its low-voltage backup-domain pin. This design connects it to 3V3.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
../../projects/Drone_Completion_RevB_2026-10-08/docs/board_review.md
```

## 8. U3 makes the boardâ€™s 3.3 V supply

![Slide 8](slides/slide-08.png)

```text
Visual evidence: actual KiCad screenshot of corrected RevB power region, captured 2026-12-02. Screenshot cropped without redrawing components or copper. Full originals and crop manifest are saved in learning/pcb-course/kicad-captures.

Notes
C12 connects the LDO input to ground. C13 connects its output to ground. C17 adds shared bulk capacitance on 3V3.
A linear regulator offers simple, quiet regulation but dissipates heat. Its current rating does not guarantee acceptable temperature in this layout.
The capacitors need short connections to the regulator and ground. Nominal capacitance can fall under DC bias.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
https://www.ti.com/lit/ds/symlink/tps7a20.pdf
```

## 9. A capacitor stores charge locally

![Slide 9](slides/slide-09.png)

```text
Notes
A capacitor stores charge between two terminals. Connected across supply and ground, it can supply a brief part of a chipâ€™s current demand.
The regulator still provides average power. A capacitor has finite capacity and real connection limits.


Sources
https://www.analog.com/media/en/training-seminars/tutorials/MT-101.pdf
```

## 10. Decoupling works through a short current loop

![Slide 10](slides/slide-10.png)

```text
Notes
Compare the complete supply-and-ground loop rather than the visible gap between component bodies. Long traces add inductance.
Both examples show the same logical connection. Their physical connection geometry differs. The drawing illustrates the principle, not measured performance.


Sources
https://www.analog.com/media/en/training-seminars/tutorials/MT-101.pdf
https://www.st.com/resource/en/application_note/an4488-getting-started-with-stm32f4xxxx-mcu-hardware-development-stmicroelectronics.pdf
```

## 11. Find the bypass capacitors around each chip

![Slide 11](slides/slide-11.png)

```text
Visual evidence: actual KiCad screenshot of corrected RevB full region, captured 2026-12-02. Screenshot cropped without redrawing components or copper. Full originals and crop manifest are saved in learning/pcb-course/kicad-captures.

Notes
Blue highlights mark all twenty capacitors, including capacitors with other functions. The labels on this slide identify the local 3V3 bypass groups.
Shared 3V3 net names do not assign a capacitor exclusively to one chip. Placement suggests the intended local load.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
```

## 12. Some capacitors serve internal regulators

![Slide 12](slides/slide-12.png)

```text
Notes
The MCU VCAP pins connect to its internal core regulator. C2 and C3 are on those nodes, not on 3V3.
The IMU has a different internal-regulator node named REGOUT. C1 bypasses that node to ground.
The capacitor values and acceptable characteristics come from the corresponding datasheet.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
https://www.st.com/resource/en/datasheet/stm32f405rg.pdf
https://product.tdk.com/system/files/dam/doc/product/sensor/mortion-inertial/imu/data_sheet/ds-000176-icm-20602-v1.1.pdf
```

## 13. The processor has several supply connections

![Slide 13](slides/slide-13.png)

```text
Visual evidence: actual KiCad screenshot of corrected RevB mcu region, captured 2026-12-02. Screenshot cropped without redrawing components or copper. Full originals and crop manifest are saved in learning/pcb-course/kicad-captures.

Notes
U1 has multiple digital supply pins plus an analog supply, ground pins, a backup-domain supply and internal-core-regulator outputs.
All main supplies use the same 3V3 rail here. Electrical connectivity does not make every physical decoupling arrangement equivalent.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
https://www.st.com/resource/en/datasheet/stm32f405rg.pdf
```

## 14. Y2 gives the processor a clock reference

![Slide 14](slides/slide-14.png)

```text
Visual evidence: actual KiCad screenshot of corrected RevB clock region, captured 2026-12-02. Screenshot cropped without redrawing components or copper. Full originals and crop manifest are saved in learning/pcb-course/kicad-captures.

Notes
The crystal and C9/C10 form the external oscillator circuit. The MCU derives its operating clocks from that reference.
Their physical traces add stray capacitance. Keep the loop compact and avoid routing unrelated fast signals nearby.
The chosen crystal has a specified load capacitance. Startup and frequency still need physical verification.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
../../projects/Drone_Completion_RevB_2026-10-08/docs/board_review.md
```

## 15. Boot, reset and programming have separate jobs

![Slide 15](slides/slide-15.png)

| Parts | Job | What to look for |
| --- | --- | --- |
| R1 | Boot selection | Pulls BOOT0 toward ground |
| SW1 and C8 | Reset | Button and filter share NRST |
| J1 | Programming and debugging | SWD signals, reset and ground |

```text
Notes
BOOT0 chooses the startup path. R1 keeps it low for the normal boot selection.
SW1 pulls NRST low. C8 filters that reset node. J1 gives a debugger access to SWDIO, SWCLK, the supply reference, ground and reset.
A reset pin is a control signal. It does not disconnect the boardâ€™s power.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb
```

## 16. Resistors can limit current or define a state

![Slide 16](slides/slide-16.png)

```text
Notes
R4 sits in series with the LED to limit current. R5 provides a default level on the IMU chip-select line.
A pull-up uses a weak connection to a supply rail. The processor can override it when it actively drives the signal.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
../../projects/Drone_Completion_RevB_2026-10-08/manufacturing/BOM_components.csv
```

## 17. U2 measures motion

![Slide 17](slides/slide-17.png)

```text
Visual evidence: actual KiCad screenshot of corrected RevB imu region, captured 2026-12-02. Screenshot cropped without redrawing components or copper. Full originals and crop manifest are saved in learning/pcb-course/kicad-captures.

Notes
The ICM-20602 combines a gyroscope and accelerometer. The gyroscope measures rotation rate. The accelerometer measures acceleration, including gravity in a stationary orientation.
SPI carries clock, chip select and data. The interrupt line tells the MCU that the sensor needs attention.
Physical orientation and vibration matter. A zero-degree footprint rotation does not prove the sensor axes match the aircraft axes.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
https://product.tdk.com/system/files/dam/doc/product/sensor/mortion-inertial/imu/data_sheet/ds-000176-icm-20602-v1.1.pdf
```

## 18. U5 measures air pressure

![Slide 18](slides/slide-18.png)

```text
Visual evidence: actual KiCad screenshot of corrected RevB baro region, captured 2026-12-02. Screenshot cropped without redrawing components or copper. Full originals and crop manifest are saved in learning/pcb-course/kicad-captures.

Notes
The BME280 measures pressure, temperature and humidity. Flight software can use pressure changes to estimate altitude.
C18/C19 bypass its supplies. R12 pulls the address-selection pin low. Its IÂ²C address is 0x76 in this design.
Its pressure opening needs an appropriate path to ambient air. Enclosure pressure changes, heat and propeller airflow can affect the reading.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf
```

## 19. IÂ²C devices share two signal lines

![Slide 19](slides/slide-19.png)

```text
Notes
IÂ²C uses clock and data lines that devices can pull low. Pull-up resistors restore a high level after devices release the line.
R8 and R9 are 4.7 kÎ© pull-ups. A smaller resistance creates a stronger pull-up but draws more current when low. The correct choice depends on bus capacitance and timing.
J9 carries 3V3, ground, clock and data for an external IÂ²C device. Verify the external moduleâ€™s voltage requirements.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
../../projects/Drone_Completion_RevB_2026-10-08/manufacturing/BOM_components.csv
```

## 20. UART links cross transmit and receive

![Slide 20](slides/slide-20.png)

```text
Notes
J4 connects the GPS to USART2. MCU PA2 TX reaches the GPS receive connection. MCU PA3 RX receives GPS transmit.
J8 connects the radio receiver to USART3. Incoming receiver commands reach the MCU RX connection.
A 5 V power pin does not by itself establish that a data pin accepts 5 V logic. Check each moduleâ€™s signal levels.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
../../projects/Drone_Completion_RevB_2026-10-08/docs/board_review.md
```

## 21. The USB data path includes protection

![Slide 21](slides/slide-21.png)

```text
Notes
USB data enters J7, passes the U4 protection network and R10/R11, then reaches the MCU. The protection device and resistors serve different purposes.
R10 and R11 are near the MCU in the actual board. U4 is on the connector path. A compact discharge return and a continuous ground reference matter.
The PCB files contain a full-speed USB route. Trace geometry and the fabricatorâ€™s real layer stack affect its electrical behavior.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
../../projects/Drone_Completion_RevB_2026-10-08/docs/board_review.md
```

## 22. USB cable detection has its own circuit

![Slide 22](slides/slide-22.png)

```text
Visual evidence: actual KiCad screenshot of corrected RevB usb region, captured 2026-12-02. Screenshot cropped without redrawing components or copper. Full originals and crop manifest are saved in learning/pcb-course/kicad-captures.

Notes
USB_VBUS reaches the input of U6. The buffer uses the boardâ€™s 3V3 supply and drives USB_DETECT to the MCU.
The selected buffer has partial-power-down protection. C20 bypasses its local supply.
USB VBUS does not connect to 5V_IN in this design, so plugging in USB alone does not power the controller.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf
../../projects/Drone_Completion_RevB_2026-10-08/docs/board_review.md
```

## 23. The battery divider makes voltage measurable

![Slide 23](slides/slide-23.png)

```text
Notes
R2 connects BAT_RAW to the measurement node. R3 connects that node to ground. Together they reduce battery voltage into the ADCâ€™s usable range.
C11 smooths fast changes at the measurement node. More filtering trades speed of response for a steadier reading.
The raw-sense path can inject current into an unpowered MCU. The source review identifies power sequencing as a physical acceptance check.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
../../projects/Drone_Completion_RevB_2026-10-08/docs/board_review.md
```

## 24. Motor power stays outside the controller

![Slide 24](slides/slide-24.png)

```text
Notes
J3 contains four command signals and ground. Those signals tell the ESCs what to do.
The battery supplies the ESC power stage directly. Keeping that high-current path off the controller reduces the routing burden and a major source of disturbance.
Output configuration, physical pin order and safe behavior still require bench verification.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
../../projects/Drone_Completion_RevB_2026-10-08/docs/board_review.md
```

## 25. Placement balances several constraints

![Slide 25](slides/slide-25.png)

```text
Visual evidence: actual KiCad screenshot of corrected RevB full region, captured 2026-12-02. Screenshot cropped without redrawing components or copper. Full originals and crop manifest are saved in learning/pcb-course/kicad-captures.

Notes
These are engineering interpretations of the observed layout, not documented explanations from the original designer.
The MCUâ€™s position affects route length. Connectors need cable access. Mounting holes and keepouts constrain all nearby parts.
Sensitive circuits need attention to return paths, heat, vibration and pressure exposure. A compact board can force compromises between those goals.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb
../../projects/Drone_Completion_RevB_2026-10-08/docs/board_review.md
```

## 26. Rule checks leave engineering questions open

![Slide 26](slides/slide-26.png)

| Review target | What the files show | What still needs checking |
| --- | --- | --- |
| MCU analog supply | Shared 3V3 bypass network | Local capacitance and return path |
| IMU supply | Local 100 nF parts and shared bulk | Manufacturerâ€™s local bypass example |
| U3 regulator | Nominal 4.7 ÂµF capacitors | Effective value under operating bias |
| Whole board | Clean saved ERC / DRC reports | Power, timing, sensors and temperature |

```text
Notes
The saved RevB reports show clean ERC and DRC checks. Those checks cover defined connectivity and manufacturing rules, not all analog behavior.
ST illustrates local analog-supply decoupling of 100 nF plus 1 ÂµF. The BOM has no dedicated 1 ÂµF capacitor. Shared rail capacitance alone does not establish local performance.
TDK illustrates 100 nF plus 2.2 ÂµF on VDD and 10 nF on VDDIO. This board uses nearby 100 nF parts and shared 4.7 ÂµF bulk. Review this local network against the intended implementation.
The existing package also requires checking the LDO capacitor effective values and testing physical behavior. These are review targets, not claims of measured failure.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/docs/board_review.md
../../projects/Drone_Completion_RevB_2026-10-08/manufacturing/BOM_components.csv
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
https://www.st.com/resource/en/application_note/an4488-getting-started-with-stm32f4xxxx-mcu-hardware-development-stmicroelectronics.pdf
https://product.tdk.com/system/files/dam/doc/product/sensor/mortion-inertial/imu/data_sheet/ds-000176-icm-20602-v1.1.pdf
https://www.ti.com/lit/ds/symlink/tps7a20.pdf
```

## 27. Practice reading three capacitors

![Slide 27](slides/slide-27.png)

```text
Notes
For each highlighted part, identify both connected nets before naming its purpose. Then inspect the physical route and ground return.
Answer in words. No calculations are needed.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb
```

## 28. Use the nets to explain the function

![Slide 28](slides/slide-28.png)

| Part | Connected node | Function |
| --- | --- | --- |
| C13 | 3V3 and GND | U3 output capacitor |
| C2 | VCAP1 and GND | MCU internal-regulator stabilization |
| C11 | VBAT_SENSE and GND | Battery measurement filter |

```text
Notes
C13 connects 3V3 to ground at the regulator output. C2 connects VCAP1 to ground. C11 connects VBAT_SENSE to ground.
The same capacitor symbol can support different functions because the surrounding circuit changes its job.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
```

## 29. Capacitor reference, C1 to C10

![Slide 29](slides/slide-29.png)

| Part | Value | Role |
| --- | --- | --- |
| C1 | 100 nF | IMU REGOUT bypass |
| C2 | 2.2 ÂµF | MCU VCAP1 stabilization |
| C3 | 2.2 ÂµF | MCU VCAP2 stabilization |
| C4â€“C7 | 100 nF each | 3V3 bypass around U1 |
| C8 | 100 nF | Reset-line filter |
| C9 / C10 | 12 pF each | Crystal load capacitors |

```text
Notes
Values identify the fitted components. They are not interchangeable simply because they share a capacitor symbol.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/manufacturing/BOM_components.csv
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
```

## 30. Capacitor reference, C11 to C20

![Slide 30](slides/slide-30.png)

| Part | Value | Role |
| --- | --- | --- |
| C11 | 100 nF | Battery ADC filter |
| C12 | 4.7 ÂµF | U3 input capacitor |
| C13 | 4.7 ÂµF | U3 output capacitor |
| C14 / C15 | 100 nF each | Local 3V3 bypass near the IMU |
| C16 | 100 nF | Additional bypass near the MCU |
| C17 | 4.7 ÂµF | Shared 3V3 bulk reservoir |
| C18 / C19 | 100 nF each | Barometer supply bypass |
| C20 | 100 nF | U6 supply bypass |

```text
Notes
C14/C15 share the 3V3 rail near the IMU and MCU. Their physical position suggests local bypassing, rather than an exclusive electrical assignment.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/manufacturing/BOM_components.csv
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb
```

## 31. Connector reference

![Slide 31](slides/slide-31.png)

| Connector | Connects to | Signals or supply |
| --- | --- | --- |
| J1 | Debugger | SWD, reset, 3V3 reference and GND |
| J3 | ESC signal harness | Four motor commands and GND |
| J4 | GPS | 5 V, GND and UART |
| J5 | Regulated power | 5V_IN and GND |
| J6 | Power / battery sensing | 5V_IN, GND and BAT_RAW |
| J7 | USB | Data, VBUS sensing and GND |
| J8 | Radio receiver | 5 V, GND and UART3 |
| J9 | External IÂ²C device | 3.3 V, GND, SCL and SDA |

```text
Notes
Pin numbers follow the PCB pad numbers. A mating connector can appear reversed when viewed from its wire side.
J5 and J6 share 5V_IN. Power sources require deliberate sequencing and compatibility checks.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/docs/connector_pin_truth.md
```

## 32. Resistor reference

![Slide 32](slides/slide-32.png)

| Part | Value | Role |
| --- | --- | --- |
| R1 | 10 kÎ© | BOOT0 pull-down |
| R2 / R3 | 47 kÎ© / 10 kÎ© | Battery measurement divider |
| R4 | 1 kÎ© | LED current limiting |
| R5 | 10 kÎ© | IMU chip-select pull-up |
| R8 / R9 | 4.7 kÎ© each | IÂ²C clock / data pull-ups |
| R10 / R11 | 22 Î© each | USB data series resistors |
| R12 | 10 kÎ© | BME280 address pull-down |

```text
Notes
R6 and R7 do not appear in the final fitted BOM. Reference-number gaps are normal after revisions.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/manufacturing/BOM_components.csv
../../projects/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml
```

## 33. Sources for a closer look

![Slide 33](slides/slide-33.png)

```text
Notes
Use the manufacturer documents for component requirements. Use the local schematic, netlist and native PCB for facts about your specific revision.
The board is an unbuilt design in the supplied records. Placement reasoning in this course is an engineering explanation, not physical validation.


Sources
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_sch
../../projects/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb
../../projects/Drone_Completion_RevB_2026-10-08/manufacturing/BOM_components.csv
https://www.st.com/resource/en/application_note/an4488-getting-started-with-stm32f4xxxx-mcu-hardware-development-stmicroelectronics.pdf
https://www.st.com/resource/en/datasheet/stm32f405rg.pdf
https://www.ti.com/lit/ds/symlink/tps7a20.pdf
https://product.tdk.com/system/files/dam/doc/product/sensor/mortion-inertial/imu/data_sheet/ds-000176-icm-20602-v1.1.pdf
https://www.analog.com/media/en/training-seminars/tutorials/MT-101.pdf
https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf
https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf
```

## 34. Your board, open in KiCad

![Slide 34](slides/slide-34.png)

```text
This is the complete unaltered KiCad PCB Editor window screenshot, 02-pcb-routing.jpg. Original board source: local/Drone_Completion_RevB_2026-10-08/hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_pcb. Zones and In1.Cu visibility were turned off for readability; no board geometry was changed. Gold routes are In2.Cu. All original UI captures and crop boundaries are preserved locally in learning/pcb-course/kicad-captures.
```

## 35. Read the real regulator schematic

![Slide 35](slides/slide-35.png)

```text
Actual KiCad Schematic Editor screenshot of the corrected RevB source, captured on 2026-12-02. Cropped from 10-schematic-power.jpg; full unaltered capture preserved locally. C12 is on 5V_IN/GND. C13 and C17 are on 3V3/GND. Matching net labels connect points without long drawn wires. Compare slide 8 to identify their physical positions. Source: local/Drone_Completion_RevB_2026-10-08/verification/final_netlist.xml and hardware/revision_B_working/Finished Autonomous Drone PCB.kicad_sch.
```
