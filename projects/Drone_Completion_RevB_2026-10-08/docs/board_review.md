# Revision B electrical and fabrication review

The new revision B replaces the defective historical handoff only inside this completion package. Fresh KiCad 10.0.5 ERC/DRC reports include warnings and errors, ignore no checks, and contain no exclusions. Both report zero issues, including schematic parity. An independent final netlist audit checks 176 intended connected pins and confirms all 47 BOM references match all 47 placement references. See `verification/release_audit.json` and `final_netlist.xml`.

## Corrected design

| Circuit | Final implementation / source verification |
|---|---|
| MCU supplies | One regulated `3V3` net reaches VBAT, VDDA and all VDD pins. Required grounds are connected. The old split-rail problem and C16's same-net capacitor error are corrected. |
| LDO | Exact TPS7A2033PDBVR, SOT-23-5: IN/EN to external 5 V, GND grounded, NC deliberately unused, OUT 3.3 V. C12 input/C13 output/C17 bulk are 4.7 µF 10 V X5R 0603; local bypass and ground returns rerouted. |
| Decoupling | MCU local 100 nF capacitors, two 2.2 µF VCAP capacitors, IMU supply/REGOUT bypass, barometer and VBUS-buffer bypass included. Critical ground pads have short returns to through vias and the adjacent ground plane. |
| GPS | PA2 USART2 TX → GPS module RX / J4.4; PA3 USART2 RX ← GPS module TX / J4.3. J4.1 now supplies external regulated 5 V. |
| USB | Micro-B device connector, USBLC6-2SC6 ESD protection, 22 Ω series resistors near MCU, ground reference, separate USB_VBUS and SN74LVC1G17DBVR buffered VBUS detection on PA9. USB does not feed the FC's 5 V rail. Buffer Ioff prevents the USB input from powering an unpowered 3.3 V rail. |
| IMU | ICM-20602: SPI1 PA4/5/6/7, interrupt PC4. FSYNC and required reserved ground pins grounded; pin 7 reserved NC. 10 kΩ CS pull-up added. Sensor identity is 0x12; actual signed axis alignment remains a physical gate. |
| Crystal | Abracon ABM8W-12.0000MHZ-8-D1X-T3, CL 8 pF, two 12 pF C0G capacitors. Rotated crystal, short surface routes, no signal vias and adjacent capacitor/crystal ground vias. |
| Reset / boot | NRST consistently named; reset switch, 100 nF reset capacitor and SWD reset connected. BOOT0 10 kΩ pull-down. |
| Motor signals | J3.1/2/3/4 are PB4/PB5/PB0/PB1, TIM3 CH1/2/3/4; J3.5 GND. ESC motor power stays off the FC PCB. Firmware owns normalized-command encoding into DShot/PWM. |
| Battery measurement | Raw battery → 47 kΩ / 10 kΩ divider → PC0 ADC10, 100 nF filter. Ratio 5.7:1; 4S full-charge 16.8 V gives nominal 2.947 V. 1% opposing resistor extremes give about 2.996 V, below 3.3 V when powered. Calibrate measured ADC scale. |
| LED | Lite-On LTST-C190KGKT with explicit 1 kΩ series resistor, active-high PB8. |
| Receiver | J8 5 V/GND/MCU USART3 RX/MCU USART3 TX on PB11/PB10. Selected iA6B uses its iBUS servo output into J8.3; J8.4 unused. |
| Height / heading | Active, available BME280 replaces unavailable BMP280. Its **larger 2.5 × 2.5 mm footprint**, pads and routing were updated; pin functions match, I²C address 0x76. J9 supplies I²C1 for the external GM10 compass; module gets 5 V through J4. |
| Grounding / routing | In1.Cu is the GND reference, with zero signal tracks. General signals use F.Cu/In2.Cu/B.Cu; 84 physical through vias, no fabricated blind/buried vias. Critical USB and crystal signal paths stay entirely on F.Cu. |
| Footprint checks | Harwin M50-3600542 pads corrected to drawing dimensions: 2.62 × 0.80 mm, row-pad centers ±1.94 mm, 1.27 mm pitch. BME and LDO footprints match the selected packages. All exact MPNs are recorded in schematic, PCB and BOM. |

## Calculations and limits

The nominal outer stack is 35 µm copper / 0.10 mm FR4 / 35 µm ground copper. USB's coupled route uses 0.18 mm width and 0.10 mm gap; fanouts spread around component pads. Sum of the connector/ESD/MCU segments is 34.031 mm D− and 35.606 mm D+, a 1.575 mm difference. This is a short full-speed USB route with uninterrupted reference, not a measured or supplier-guaranteed 90 Ω channel. Have the fabricator confirm the actual dielectric/copper stack and differential impedance tolerance; revise geometry and rerun DRC/exports if its stack differs.

An independent headless build of the **unmodified KiCad 10.0 coupled-microstrip calculation library** gives **86.367 Ω** for the nominal straight-pair geometry (FR4 εr=4.5, 0.10 mm reference distance, 35 µm copper, 0.18 mm width, 0.10 mm gap, 12 MHz). This bare-conductor model is within the 90 Ω ±15% USB reference band; it excludes soldermask, pad/fanout discontinuities and actual vendor tolerances. At 0.21 mm reference distance it gives 106.189 Ω, so a supplier's default thicker outer dielectric must not silently replace the specified stack. `verification/usb_impedance.json` and the bundled licensed calculation source reproduce the estimate. [KiCad calculator documentation](https://docs.kicad.org/7.0/en/pcb_calculator/pcb_calculator.html), [TI USB layout guidance](https://www.ti.com/video/6087491555001).

Crystal load estimate: CL = (12 pF × 12 pF)/(24 pF) + estimated 2 pF stray = 8 pF. Using 100 Ω maximum ESR and 2 pF maximum C0, the approximate critical transconductance is 0.227 mA/V; the MCU's 5 mA/V minimum gives about 22× margin under those assumptions. Actual stray capacitance, frequency, startup and crystal drive level remain measurement requirements. Do not describe estimated stray capacitance as measured.

Planning 3.3 V load is 150 mA, including MCU, IMU, barometer, LED and pull-ups, against a 300 mA LDO rating. At 5 V input this dissipates about 0.255 W. This is a load allowance, not a measured worst-case assembled current/temperature. Restrict external J9 3.3 V loads until current and temperature are measured. The selected 500 mA buck also supplies GPS/RX; their combined peak demand must be checked.

Murata C12/C13 nominal 4.7 µF parts have substantial capacitance headroom, but the complete manufacturer DC-bias/temperature curve was not available in this session. Assembly release requires confirmation that effective input and output capacitance satisfies the TPS7A20 datasheet (at least 1 µF) at the actual bias and temperature. Record any qualified substitute and rerun BOM/footprint checks.

**Power sequencing:** BAT_RAW is sensing only. Its divider can inject current into an unpowered MCU (roughly 0.35 mA at 16.8 V); USB alone cannot power the FC. Connect the buck and FC to the same battery source, and disconnect raw sensing whenever external 5 V is absent. Test the 5 V-loss/raw-present case with current limiting. No reverse-polarity or raw-LiPo protection is claimed on the 5 V input. Never connect battery voltage there.

## Primary references

- [STM32F405/407 datasheet](https://www.st.com.cn/resource/en/datasheet/stm32f405rg.pdf) and [RM0090](https://www.st.com/resource/en/reference_manual/dm00031020-stm32f405415-stm32f407417-stm32f427437-and-stm32f429439-advanced-armbased-32bit-mcus-stmicroelectronics.pdf).
- [TPS7A20](https://www.ti.com/lit/ds/symlink/tps7a20.pdf), [SN74LVC1G17](https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf), [USBLC6-2](https://www.st.com/resource/en/datasheet/usblc6-2.pdf).
- [Bosch BME280](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf), TDK-authored ICM-20602 datasheet archived in `procurement/tdk_icm20602.pdf`.
- [Abracon ABM8W](https://abracon.com/datasheets/ABM8W.pdf), [Harwin exact header](https://www.harwin.com/products/M50-3600542), [Amphenol connector drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/10103594.pdf), [JST GH](https://www.jst.com/products/crimp-style-connectors-wire-to-board-type/gh-connector/).
- [JLCPCB fabrication capabilities](https://jlcpcb.com/capabilities/pcb-capabilities): compare the final dimensions with the selected quote process. This is capability research, not vendor DFM acceptance.
