# Project Summary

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

## Safety rule

Never represent this project as flight-ready based on compilation or simulation.
Motors must default disarmed, and physical testing must initially use no propellers.
