# Project Summary

## Current completion package — 2026-10-08 revision B

The final [audited ZIP](C:/Users/micha/Downloads/Drone_Completion_RevB_2026-10-08.zip)
was completed: 14,341 archived files passed CRC and individual SHA-256 checks.
Archive SHA-256: `7baf722845deef9b2a94ef560f6eb3b89bbb9e0457f63d044dbbd22ce6bb43ab`.
Its `PACKAGE_VALIDATION.json` records the digital checks; its README and remaining
blockers document the physical/procurement gates. Final build is 577,936 bytes,
with corresponding source hashes and an independent build without Git metadata.

The newer completion work is under `working/drone_completion_2026-10-08` and is
assembled for delivery at `C:/Users/micha/Downloads/Drone_Completion_RevB_2026-10-08`.
Its corrected KiCad sources replace the defects described in the historical
sections below: fresh ERC/DRC/parity are all zero, with no ignored checks.
Manufacturing exports, exact-MPN BOM/CPL, preserved five-part CAD plus ESC adapter,
populated-envelope fit checks, full INAV 9.1 source and compiled arming-locked
bench firmware, wiring/configuration/missions and test evidence are supplied.
Physical board/function/flight verification remains required. Frame slice mass
estimate is 118.79 g; actual printed mass is unknown. Observed core purchases cost
$242.38; complete planning estimate with unquoted allowances is $474.92 against
the user's $100 budget. No purchases were made. The old unsafe sources remain
historical and must not be fabricated. Read the new package README/board review
for current facts rather than using the older assessment below.

## Objective

Design a clean, modular flight-control firmware stack for a completely custom
quadcopter PCB using an STM32F405RGT6. Development should maximize host-side
testing before hardware is manufactured and progress through controlled,
props-off bring-up before any flight attempt.

## Intended hardware

- STM32F405RGT6, LQFP64, 3.3 V logic
- 12 MHz Abracon crystal; intended 168 MHz system clock
- ICM-20602 over SPI1: PA5 SCK, PA6 MISO, PA7 MOSI, PA4 CS, PC4 INT
- Four external ESC signals from TIM3: PB4/PB5/PB0/PB1
- External GPS intended on USART2 PA2/PA3
- USB FS device on PA11/PA12, initially CDC
- Battery divider on PC0: 47 kΩ / 10 kΩ with 100 nF filter
- Active-high status LED on PB8
- SWD on PA13/PA14 with NRST available
- External regulated 5 V input feeding an intended 3.3 V TPS7A20 regulator

The final ESC, GPS, command link, barometer, magnetometer, motor numbering,
aircraft-forward direction, and motor rotation convention remain unresolved.

## Firmware completed so far

- Board configuration constants
- Portable sensor, attitude, navigation, battery, command, and motor structures
- Callback-based ICM-20602 register driver and sample conversion
- Backend-neutral motor-output interface with disarmed-safe behavior
- Battery ADC conversion with calibration scale
- PID controller with limiting and conditional anti-windup
- Quad-X mixer skeleton with explicit unverified geometry assumptions
- BOOT/SENSOR_INIT/DISARMED/ARMED/FAILSAFE state machine
- Host unit tests and a simple synthetic roll-disturbance simulator
- CMake host build; unit tests compile and pass

Not yet implemented: Cube-generated STM32 startup/peripheral code, HAL adapters,
deterministic scheduler, IMU calibration, axis remapping, attitude estimator,
cascaded flight controllers, command receiver, NMEA/UBX parsing, production
watchdog/failsafe logic, navigation, altitude control, or flight tuning.

## PCB review outcome

The PCB is not fabrication-ready. Source and Gerber review confirmed split 3.3 V
rails, disconnected GPS UART pins, an unsafe/ambiguous LED resistor value,
floating IMU FSYNC, poor placement of critical bypass/core-regulator capacitors,
and questionable high-speed/ground-return routing. The actual PCB fabrication
envelope is 43.05 × 47.05 mm with a 35 × 38 mm M2 mounting pattern.

## Development sequence

1. Correct schematic connectivity, exact part numbers, values, and ERC errors.
2. Update PCB from schematic; redo power, VCAP, crystal, IMU, USB and plane layout.
3. Run ERC/DRC and independent fabrication review.
4. Generate a real STM32CubeIDE project and thin hardware adapters.
5. Perform current-limited power checks and SWD/LED/clock bring-up.
6. Validate USB, IMU, ADC, GPS and motor waveforms with props removed.
7. Implement calibration, quaternion attitude estimation, deterministic timing,
   cascaded control, command input, arming interlocks and failsafes.
8. Proceed through restrained testing and stable manual flight before autonomy.

## Larger-drone baseline review — 2026-10-08

The newer larger-drone handoff schematic/PCB match upstream commit
`e7076fa87132b95e27914777fc982f5a91720f64` (2026-09-09). A separate, unmodified
baseline and fresh KiCad 10.0.5 reports are under
`working/larger_drone_2026-10-08/`. The newer schematic contains added components
and corrections that have not been transferred to the PCB: fresh parity checking
reports 48 mismatches. Fresh ERC reports 8 warnings and DRC 22 warnings.

The newer schematic still leaves U3 OUT disconnected from the MCU/IMU `+3V3`
rail; C16 has both terminals on `+3V3`. Neither this newer baseline nor the
historical hardware is fabrication-ready. See
`working/larger_drone_2026-10-08/docs/completion_assessment.md` for current
source-derived findings and the larger-frame integration decisions. Original
hardware and firmware were not edited. The earlier intended-hardware values
above remain provisional until the corrected system is reviewed.

## Safety rule

Never represent this project as flight-ready based on compilation or simulation.
Motors must default disarmed, and physical testing must initially use no propellers.
