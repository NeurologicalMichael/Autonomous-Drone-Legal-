# STM32F405 Autonomous Drone PCB Fabrication Review

**Historical review:** This document applies to the original unsafe revision.
The corrected 2026-10-08 revision B sources and new manufacturing/engineering
review are in `working/drone_completion_2026-10-08/` and the delivered package
`C:/Users/micha/Downloads/Drone_Completion_RevB_2026-10-08/`. Fresh revision B
ERC/DRC/parity report zero issues. Read its `docs/board_review.md` for current
component/stack/physical release gates. Do not apply this historical baseline's
pinout or defective files to the corrected board.

## Decision

**Do not fabricate this revision and do not generate board-ready firmware for it yet.**

The original KiCad project directory was subsequently reviewed, including
`Finished Autonomous Drone PCB.kicad_sch`, `Finished Autonomous Drone
PCB.kicad_pcb`, the placement file, and the saved ERC/DRC reports. These sources
confirm the Gerber findings and reveal additional value/part-selection problems.
There are two definite blocking connectivity errors:

1. STM32 pins PA2 and PA3 are unconnected; the GPS connector's `GPS_TX` and
   `GPS_RX` nets do not reach USART2.
2. The regulator/IMU rail is named `+3V3`, while all MCU supply pins use a
   separate `+3.3V` net. No bridge between these nets appears in the fabrication
   data, so the regulator does not power the MCU rail.

The schematic also assigns R4, the LED series resistor, the value `1`, not `1k`.
That must be corrected before a BOM is generated.

## Evidence scope

- KiCad Pcbnew 10.0.5 generated the files on 2026-08-23.
- Four copper layers, nominal thickness 1.6 mm.
- Fabrication job size: **43.05 mm × 47.05 mm**, not approximately 35 × 35 mm.
- Four NPTH M2 holes are 2.2 mm diameter, at 35 mm horizontal × 38 mm vertical
  center spacing.
- Gerber attributes identify component references, pad numbers, pin names, and
  net names. The source schematic was used for component values.
- The saved ERC report contains one power-not-driven error, four dangling-wire
  warnings, and isolated `GPS_TX`/`GPS_RX` label warnings.
- The saved DRC report has 22 warnings, including two dangling GND tracks. Its
  “0 unconnected pads” result does not mean GPS is connected: PA2/PA3 are assigned
  explicit `unconnected-(...)` nets, so the PCB connectivity matches the broken
  schematic and passes that particular DRC count.

## Subsystem review

| Subsystem | Schematic/fabrication finding | Firmware implication | Issue / verify |
|---|---|---|---|
| Power rails | U3 OUT and IMU VDD/VDDIO use `+3V3`; MCU VDD, VDDA and VBAT use `+3.3V`. | MCU likely receives no regulated supply; no firmware can run. | **BLOCKER: merge/correct the rails in the schematic and reroute.** |
| 5 V input | J5 pin 1 and J6 pin 1 feed `5V_INPUT`; U3 IN and EN use that net. J6 pin 3 is `BAT_RAW`. | Firmware must not assume USB or battery powers the FC. | Confirm connector pinout and ensure raw LiPo can never reach `5V_INPUT`. Add reverse/overvoltage protection policy if required. |
| Regulator | U3 pin functions match OUT/GND/EN/IN/exposed-pad. The schematic value is only generic `TPS7A20xxxDQN`, not a fixed 3.3 V ordering code. C12=1 µF is physically far from U3; C5=0.1 µF is also not tight to U3. | Supply instability/brownout can look like firmware crashes. The shown output capacitor may not match the intended approximately 1 µF value. | **Select the exact fixed-3.3 V MPN, validate its pinout/footprint, use its required capacitor values, and place them immediately beside IN/OUT/GND.** |
| MCU | U1 is a 64-pin STM32 footprint. VDD/VSS, VDDA/VSSA, VBAT, VCAP, BOOT0 and signal attributes are visible. | Target remains STM32F405RGT6 only after BOM/schematic confirmation. | Values and exact part number cannot be proven from Gerbers. |
| MCU decoupling | C2 and C3 are connected to VCAP1/VCAP2 but are roughly 20+ mm from the corresponding MCU pins and use long routed paths. Their schematic values are `2.2` with no unit. C4/C5/C6/C7 are 0.1 µF and C13 is 1 µF. | Core regulator may become unstable; firmware behavior would be undefined. | **BLOCKER: explicitly value each VCAP capacitor as 2.2 µF and place it immediately at its VCAP pin with a very short ground return.** Place one 100 nF VDD capacitor at each VDD pin pair and verify VDDA/bulk treatment against ST guidance. |
| Clock | Y1 connects to PH0/PH1; C9/C10 are each valued `8.2` with no unit and connect each crystal node to GND. Y1's schematic value is merely `Crystal`; the Abracon MPN is not stored. Network is several millimetres from the MCU and not especially compact. | 168 MHz PLL and USB depend on reliable HSE startup. | Enter the full crystal MPN and explicit pF units. Tighten placement, keep both traces short/symmetric, avoid vias and plane splits. The specified crystal is 8 pF CL; two 8.2 pF capacitors may under-load it after stray capacitance. Recalculate using estimated stray capacitance and STM32 oscillator guidance. |
| Reset / BOOT | BOOT0 goes through R1 to GND. NRST is consistently misspelled `/NSRT`, and connects U1, SWD reset, SW1 and C8-to-GND. | Function can work despite the net name typo. | Correct name for clarity; verify R1=10 kOhm, C8 value, reset switch behavior, and NRST routing. |
| SWD | PA13→J1 SWDIO, PA14→J1 SWCLK, NRST and grounds are present. SWO is unconnected. | Use Serial Wire, not full JTAG, so PB4 remains available. | Confirm J1 physical orientation/keying and pin-1 mark. |
| IMU | U2 pinout matches ICM-20602: PA5→SPC, PA7→SDI, PA6←SDO, PA4→CS, PC4←INT. VDD/VDDIO use `+3V3`; REGOUT uses C1. Pins 9–13/15 are grounded by the footprint net naming. | SPI1 mapping is confirmed, subject to fixing power. | **FSYNC pin 8 is explicitly unconnected; TDK specifies grounding it when unused.** Pin 7 correctly remains unconnected. Add a defined CS power-up state; verify local bypass placement and values. |
| IMU orientation | In the top Gerber view, U2 pad 1 is at the upper-left of the package. No board-forward/body-axis arrow exists in the fabrication set. | A final sensor-to-body transform cannot be safely encoded. | Mark aircraft-forward on PCB/schematic and provide `.kicad_pcb`; then derive and bench-verify all three signed axes. Do not infer body axes from connector orientation. |
| Motors | PB4/PB5/PB0/PB1 reach J3 pins 1/2/3/4; J3 pin 5 is GND. | TIM3 CH1–CH4 mapping is confirmed. | ESC model/protocol, pin order, logic levels, pulse range, motor position and rotation remain unknown. No flight mixer may be finalized. |
| GPS | J4: pin 1 `+3V3`, pin 2 GND, pin 3 `GPS_TX`, pin 4 `GPS_RX`. U1 PA2 and PA3 are explicitly unconnected. | USART2 cannot communicate with J4. | **BLOCKER: connect PA2/TX to the connector net intended for GPS RX, and PA3/RX to GPS TX.** Confirm GPS supply/logic levels and connector convention. |
| USB | J7 VBUS is `+5V`; D−→PA11 and D+→PA12; ID is unconnected; shield and pin 5 are GND. PA9 is unconnected, and `+5V` is separate from `5V_INPUT`. No obvious USB ESD component is present. | Device-only USB may be configured with VBUS sensing disabled, but attach behavior for a self-powered FC needs a deliberate design. | Decide bus-powered vs self-powered behavior. For self-powered operation, add a compliant VBUS-detect design to PA9 or another documented mechanism. Review ESD protection, shield strategy, 90-ohm differential routing and return continuity. D+/D− are not consistently routed as a tightly coupled differential pair. |
| Battery ADC | J6 pin 3→`BAT_RAW`; R2→`VBAT_SENSE`; R3 and C11→GND; PC0 receives `VBAT_SENSE`. | ADC1 IN10 mapping and divider topology are confirmed. | Values/tolerances are not in Gerbers. Verify R2=47 kOhm, R3=10 kOhm, C11=100 nF, BAT_RAW connector source, ground return, clearance/noise routing and maximum fault voltage. |
| LED | PB8→R4→D1 anode; D1 cathode→GND. The schematic value of R4 is `1`. | LED is active high, but a 1 Ω fitted resistor could overload the GPIO/LED. | **BLOCKER: change R4 to an explicit `1 kΩ` (or recalculate for the selected LED) before BOM export.** Store the LED MPN/polarity. |
| Inner layers | In1 is a poured plane but is cut by numerous long routed clearances; In2 is mainly signal routing. | High-speed and analog return paths may cross plane slots, increasing noise and EMI. | Rework stack/routing so one adjacent layer is an uninterrupted GND reference. Avoid routing signals through the GND plane and add purposeful stitching vias. |
| Unused MCU pins | Most unused pins carry explicit unconnected net attributes. | Configure unused GPIO as analog/no-pull after confirming no test pads or future uses. | PA9 is especially important because of USB VBUS policy. Preserve SWD pins. |
| Mechanical | Actual job is 43.05 × 47.05 mm. H1–H4 are 2.2 mm NPTH with centers at (110,82), (145,82), (110,120), (145,120) mm. | No firmware effect. | Update chassis envelope; 35 × 38 mm hole spacing cannot fit on a 35 × 35 mm board. Check connector access and keepouts. |
| External connectors | J1 SWD, J3 ESC, J4 GPS, J5 5 V/GND, J6 5 V/GND/BAT_RAW, J7 USB are identifiable. | Connector-specific drivers remain conditional. | Provide manufacturer part numbers, mating harness orientations and pin-1 drawings for J1/J3/J4/J5/J6. |

## Confirmed MCU pin map from Gerber attributes

| MCU pin | Fabricated connection | Status |
|---|---|---|
| PA2 / USART2_TX | Unconnected | **Conflict: GPS unavailable** |
| PA3 / USART2_RX | Unconnected | **Conflict: GPS unavailable** |
| PA4 | ICM-20602 CS | Confirmed |
| PA5 / SPI1_SCK | ICM-20602 SPC | Confirmed |
| PA6 / SPI1_MISO | ICM-20602 SDO | Confirmed |
| PA7 / SPI1_MOSI | ICM-20602 SDI | Confirmed |
| PA9 | Unconnected | USB VBUS sensing absent |
| PA11 | USB D− | Confirmed |
| PA12 | USB D+ | Confirmed |
| PA13 | SWDIO | Confirmed |
| PA14 | SWCLK | Confirmed |
| PB0 / TIM3_CH3 | J3 MOTOR3 | Confirmed |
| PB1 / TIM3_CH4 | J3 MOTOR4 | Confirmed |
| PB4 / TIM3_CH1 | J3 MOTOR1 | Confirmed |
| PB5 / TIM3_CH2 | J3 MOTOR2 | Confirmed |
| PB8 | R4→LED anode; LED cathode to GND | Active-high confirmed |
| PC0 / ADC123_IN10 | VBAT_SENSE | Confirmed |
| PC4 | ICM-20602 INT | Confirmed |
| PH0 / PH1 | 12 MHz crystal network | Topology confirmed; values/quality need review |
| NRST | SWD reset, reset switch and capacitor | Connected; net misspelled NSRT |

## CubeMX configuration after the PCB is corrected

Do not freeze an `.ioc` against the defective netlist. After rerouting and a new
review, use this baseline:

- MCU: STM32F405RGT6, LQFP64; SYS debug = Serial Wire.
- RCC: HSE crystal/resonator, 12 MHz.
- PLL: PLLM=12, PLLN=336, PLLP=2, PLLQ=7.
- SYSCLK/HCLK: 168 MHz; APB1: 42 MHz (/4); APB2: 84 MHz (/2); USB: 48 MHz.
- SPI1 master full duplex: PA5/PA6/PA7, software NSS, 8-bit, MSB first, mode 0
  initially, prescaler /16 (5.25 MHz), then validate against the IMU datasheet.
- PA4: GPIO output, default high before SPI initialization; label IMU_CS.
- PC4: GPIO EXTI input matching the programmed ICM interrupt polarity.
- USART2 asynchronous: PA2 TX and PA3 RX only after those traces are added.
  Baud and DMA settings remain UNKNOWN until the GPS is selected. Prefer circular
  RX DMA plus idle-line detection.
- ADC1 IN10 on PC0: 12-bit, ADC clock PCLK2/4, long sample time (for example 144
  cycles), software/timer scheduled around 10 Hz; calibrate with VREFINT and a
  meter.
- TIM3 CH1–CH4 on PB4/PB5/PB0/PB1. Use a 1 MHz counter tick (PSC=83). Leave
  channels disabled at boot. ARR/pulse range remain UNKNOWN until the ESC is
  selected; do not encode an assumed 400 Hz flight protocol as final.
- USB OTG FS Device Only on PA11/PA12, CDC middleware. The current board would
  require VBUS sensing disabled, but hardware should first be revised to make the
  self-powered/bus-powered policy explicit.
- PB8 GPIO output, default low.
- Independent watchdog: enable only after the scheduler and fault policy are
  implemented; choose timeout from measured worst-case execution time.
- Reserve PA13/PA14 and configure unused confirmed pins as analog/no-pull.

## Recommended firmware structure

Keep the existing split:

```text
Core/                     Cube-generated startup and board adapters
Common/                   Shared types, units and configuration
Drivers/imu/              ICM-20602 register driver and STM32 SPI adapter
Drivers/gps/              Byte transport plus separate NMEA/UBX parsers
Drivers/motors/           Normalized output API plus PWM/DShot backends
Drivers/battery/          ADC conversion and filtering
Drivers/usb/              Nonblocking CDC transport
Flight/attitude/          Quaternion estimator
Flight/pid/               Portable controllers
Flight/mixer/             Mixer selected from verified airframe geometry
Flight/navigation/        Sensor-independent navigation interfaces
Flight/failsafe/          State machine, health and timeout policies
Tests/                    Host unit tests
Simulation/               Deterministic sensor/airframe harness
```

## First minimal bring-up milestone

After the schematic and PCB are corrected and re-reviewed:

1. Power-only inspection with current-limited 5 V; verify 3.3 V, ripple, regulator
   temperature, NRST, BOOT0 and every MCU supply pin before fitting/starting code.
2. Program by SWD and run only a clock/status-LED test.
3. Confirm HSE/PLL clocks through firmware diagnostics or MCO/test equipment.
4. Enumerate USB CDC using the finalized VBUS design.
5. Read ICM WHO_AM_I, then stream stationary raw samples with motors disconnected.
6. Validate PC0 against known battery-divider input voltages.
7. Validate all TIM3 pins with an oscilloscope, props and ESC disconnected.

## Required files/information for the next review

- Corrected `.kicad_sch` and `.kicad_pcb` source files after the named issues are
  fixed and footprints are updated from the schematic.
- BOM with manufacturer part numbers and explicit units for every value.
- Pick-and-place/position file and the intended aircraft-forward direction.
- Final ESC model, connector/harness drawing and protocol documentation.
- Final GPS model, supply/logic level, protocol, baud and update rate.
- PCB fabricator's actual 4-layer stackup and controlled-impedance capability.
- DRC report and ERC report after correcting the named nets.
