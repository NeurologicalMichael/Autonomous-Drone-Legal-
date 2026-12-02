# Custom STM32F405 Quadcopter Firmware Scaffold

This repository is the first, deliberately small firmware slice for the custom
STM32F405RGT6 board. It contains portable flight-control modules, hardware-facing
driver interfaces, and host tests. It does **not** arm motors automatically and
is not flight-ready.

## Layout

- `Core/Inc/board_config.h` — authoritative PCB pin/clock constants.
- `Common/Inc/flight_types.h` — shared sensor, motor, navigation, and command types.
- `Drivers/imu/` — ICM-20602 register-level driver using injected SPI callbacks.
- `Drivers/motors/` — normalized motor API with a replaceable PWM/DShot backend.
- `Drivers/battery/` — ADC-code to battery-voltage conversion.
- `Flight/pid/` — portable PID with output limiting and anti-windup.
- `Flight/mixer/` — normalized Quad-X mixer.
- `Flight/failsafe/` — explicit safety/arming state machine.
- `Tests/` — host unit tests.
- `Simulation/` — small deterministic synthetic-data harness and CSV logger.
- `docs/cubeide_setup.md` — STM32CubeIDE/.ioc setup and integration notes.

## Host build

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
./build/flight_sim       # Windows multi-config generators may use build/Debug/
```

The host build intentionally excludes STM32 HAL startup and peripheral adapter
code. Generate those files with CubeIDE, then connect HAL handles to the callback
interfaces described in `docs/cubeide_setup.md`.

## Safety boundary

The state machine starts in `FLIGHT_STATE_BOOT`, requires successful sensor
initialization, then enters `DISARMED`. Arming requires an explicit request plus
healthy IMU and command link. Any critical fault commands the motor abstraction
to its safe output. This scaffold is for bench testing with props removed.
