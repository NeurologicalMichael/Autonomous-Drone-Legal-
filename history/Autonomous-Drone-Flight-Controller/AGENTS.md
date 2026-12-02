# Codex Project Instructions

This is a real custom-flight-controller project. Prioritize correctness,
traceability, modularity, testability, and physical safety.

## Source of truth

- Treat corrected KiCad schematic/PCB sources and selected-component datasheets
  as authoritative for board-specific facts.
- Do not invent unspecified electrical values, connector pinouts, sensor
  orientation, ESC behavior, command protocols, or airframe geometry.
- Mark unresolved inputs as `UNKNOWN / NEEDS VERIFICATION`.
- Files under `hardware/**/current_revision_UNSAFE` are historical evidence and
  must never be described or used as fabrication-ready outputs.

## Firmware architecture

- Keep STM32 HAL/LL and peripheral code separate from portable algorithms.
- C is the primary language.
- Attitude, PID, mixer, navigation, and failsafe logic must compile on a host PC.
- Hardware drivers should use narrow interfaces or injected callbacks.
- Motor drivers consume normalized commands and own PWM/DShot conversion.
- Preserve the ability to add barometer, magnetometer, and external navigation
  sensors without rewriting the flight-control core.

## Safety

- Default to disarmed and safe/disabled motor outputs.
- Never add automatic arming.
- Require healthy sensors, valid timing, a defined command link, reasonable input
  state, and an explicit arm request before arming.
- Critical failures transition to a defined safe state.
- All initial hardware and ESC tests use no propellers.
- Compilation, unit tests, or simple simulation do not establish flight safety.

## Working order

Fix and re-review hardware before creating board-ready bring-up firmware. Then
follow incremental bring-up: power, SWD/LED, clocks, USB, IMU identity/raw data,
ADC, GPS, oscilloscope-only motor outputs, calibration, estimator, controller,
command link/failsafes, restrained testing, stable manual flight, and only then
autonomous navigation.

Read `PROJECT_SUMMARY.md` and `docs/pcb_fabrication_review.md` before making
hardware-specific changes.
