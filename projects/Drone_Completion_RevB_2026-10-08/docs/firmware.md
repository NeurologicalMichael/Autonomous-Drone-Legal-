# Firmware implementation, build and waypoint operation

The release uses the complete INAV 9.1.0 source at commit `e519b69b02e27c8bdc03b4a0889f1baaae211a54`, with a custom `LARGERDRONEF405` target and tracked integration changes. Full corresponding source and GPL/third-party licenses accompany the binary. `firmware/integration.patch` records modifications to existing upstream files; new target/codec files are supplied directly. The old small portable scaffold is historical and is not the aircraft firmware.

## Implemented software

| Function | Code / integration |
|---|---|
| MCU startup/peripherals | F405RG 1 MB, HSE 12 MHz, PLL M12/N336/P2/Q7 → 168 MHz core / 48 MHz USB; INAV STM32 StdPeriph drivers and scheduler |
| IMU/calibration | SPI1 ICM-20602 via MPU6500-family driver with explicit WHO_AM_I 0x12 support; gyro/accelerometer calibration, filters and sensor diagnostics |
| Attitude/stabilization | INAV attitude estimation, cascaded rate/attitude PID, limiting and multirotor mixer; host-compilable algorithms separated from peripheral code |
| Motor interface | PB4/PB5/PB0/PB1 TIM3 CH1..4; independent DShot DMA streams. Target mixer passes normalized 0..1 commands to driver; codec owns PWM/DShot conversion, invalid values stop output, reserved DShot commands 1..47 are excluded. |
| Height/heading | BME280 uses existing BMP280 driver, which recognizes BME ID 0x60; I²C1 0x76. Compass driver autodetection for the actual GM10 revision. |
| GPS/link | UBX parsing/autoconfiguration USART2; iBUS commands USART3; USB MSP/CLI with external-VBUS software attach/detach gate |
| Power/arming | ADC1 PC0 divider, calibration/voltage monitoring; no automatic arming, explicit receiver arm switch and low throttle; permanent target guard refuses every active arming-disable condition |
| Navigation/failsafes | INAV waypoint mission storage, navigation, altitude control, RTH and landing states; RTH receiver-loss configuration and sensor-dependent emergency behavior |
| CPU backstop | Independent F405 IWDG, enabled after initialization; /256, reload 1023 (8.192 s at nominal 32 kHz LSI). Kick only after scheduler return with advancing system time, at ≥100 ms intervals. Failed start blocks target arming. Hardware timing/ESC stop-on-signal-loss still require tests. |

The release has `LARGERDRONE_BENCH_BUILD` compiled in. `tryArm()` sets hardware-failure arming disable and returns before every arming override. The permanent health/watchdog guard remains even if that bench macro is removed in a later physically qualified source revision. There is no flight-approved binary in this release. Deliberately commanded Configurator motor tests are allowed while disarmed only with a healthy USB command link; USB disconnect/host close clears the latched bench commands and reconnect does not resume them. All propellers must be removed. This link guard does not couple autonomous armed flight to USB.

Actual signed IMU axes remain **UNKNOWN / NEEDS VERIFICATION**. `CW0_DEG` is an explicitly provisional bring-up reference. Verify forward/right/up signed sensor responses, set final alignment, recalibrate and rebuild before removing the bench gate. Controller gains are default and **UNTUNED**; long printed arms make vibration/tuning a material physical requirement.

## Artifacts and reproducible build

`firmware/builds/inav_9.1.0_LARGERDRONEF405_RevB_BENCH.hex/.bin/.elf/.map` correspond to the supplied source. Flash base is **0x08000000**. The release occupies 577,936 B of the 896 KiB program region; normal RAM 79,300 B of 128 KiB, CCM 21,144 B of 64 KiB. A separate 128 KiB flash configuration region is reserved. See `firmware/builds/build_provenance.json` for hashes/tool versions. The extracted source without Git metadata was independently built, then rebuilt after the final USB command-link safeguard. There is no flash bootloader offset in this target.

Build prerequisites: Python 3, CMake 3.30+ (tested Windows 4.4.4), Ninja, Ruby with YAML/ERB/JSON (tested Ruby 3.2), ARM GNU 13.2.Rel1 GCC 13.2.1. On Windows extract the ARM toolchain into `firmware/inav/tools/arm-gnu-toolchain-13.2.rel1/` so `bin/arm-none-eabi-gcc.exe` exists. Toolchains/runtime distributions are not bundled. Keep the extracted package path short, for example `C:\DroneRevB`, to avoid Windows native STEP/build path limits.

Run from the package root with CMake/Ninja/Ruby on PATH:

```powershell
python tools/build_release.py
```

The script checks the bench guard, configures the supplied source, builds the target and exports artifacts without touching a device. Its `--help` accepts tool locations. Linux host tests and SITL need GCC/G++/Make, Ruby, CMake and Python:

```sh
cmake -S firmware/inav -B firmware/build-tests -DTOOLCHAIN=none
cmake --build firmware/build-tests --parallel 6
ctest --test-dir firmware/build-tests/src/test --output-on-failure
cmake -S firmware/inav -B firmware/build-sitl -DSITL=ON -DCMAKE_BUILD_TYPE=Debug
cmake --build firmware/build-sitl --target SITL --parallel 6
python3 tools/test_sitl.py
python3 tools/test_cli_profile.py
python3 tools/test_mission_compile.py
gcc -std=c11 -Wall -Wextra -Werror -fsanitize=undefined firmware/tests/motor_boundary_test.c -lm -o firmware/motor_boundary_test
./firmware/motor_boundary_test
gcc -std=c11 -Wall -Wextra -Werror -fsanitize=undefined -Ifirmware/tests/watchdog_stubs firmware/tests/watchdog_register_test.c -o firmware/watchdog_register_test
./firmware/watchdog_register_test
```

The host commands rebuild binaries; protocol tests terminate their own SITL process. Run protocol tests sequentially because TCP ports 5760/5761 are shared. Full SITL command/mission testing is implemented, but **no closed-loop aerodynamic simulation** was completed. Disabled upstream `.cc.txt` tests are not counted as passes. Physical failsafe/navigation reliability is not established by the 41 active host tests.

## Flash and configure

Use SWD initially, target externally powered by current-limited regulated 5 V. For an actual verified CMSIS-DAP probe, an OpenOCD command is:

```sh
openocd -f interface/cmsis-dap.cfg -f target/stm32f4x.cfg -c "program firmware/builds/inav_9.1.0_LARGERDRONEF405_RevB_BENCH.hex verify reset exit"
```

Do not issue it until target voltage, pinout and sensor supply checks pass. This session did not connect/flash hardware. INAV Configurator must match the 9.1 firmware family; use its official release, inspect detected hardware and apply `firmware/config/bench_and_manual.cli` only after clocks, identities and signed axes are verified. `baro_hardware = BMP280` is intentionally the driver enum for the physically selected BME280.

Tiny2040 reuse is possible as a candidate SWD probe: its exposed GPIO2→SWCLK/J1.4, GPIO3→SWDIO/J1.2, optional GPIO1→NRST/J1.10, GND→J1 ground. The official [Raspberry Pi debugprobe source](https://github.com/raspberrypi/debugprobe) provides Pico GPIO2/3/1 configuration; [Pimoroni Tiny2040](https://shop.pimoroni.com/products/tiny-2040) and the [official SDK board header](https://github.com/raspberrypi/pico-sdk/blob/master/src/boards/include/boards/pimoroni_tiny2040.h) establish the RP2040 board family. Prefer a board-specific `pimoroni_tiny2040` build and verify the actual 2 MB/8 MB variant; the Pico build's LED GPIO25 differs from Tiny2040. Back up any existing program before replacing it, verify CMSIS-DAP enumeration/SWD, and never connect the Tiny 5 V output to a 3.3 V FC pin. No Tiny firmware/probe was physically tested or claimed ready. Borrowing a known-good SWD probe is the straightforward alternative until this reuse is validated.

## Receiver loss, return and landing

Configure iA6B RF failsafe so the FC actually recognizes loss: preferably supported **no-output iBUS**; otherwise verified invalid-throttle output below the FC's valid input range per the [INAV FlySky failsafe guidance](https://inavflight.github.io/docs/5.1.0/features/Failsafe/). iBUS checksum-valid frames contain no RF-loss status flag in this driver. A receiver that holds normal valid frames after transmitter shutdown defeats timeout detection. Turn off the transmitter with props removed and prove FC link-loss detection/RTH state entry; do not accept stick freezing as a successful failsafe test.

RTH requires valid home/GPS, heading and altitude/stabilization sensors. Loss of GPS can force emergency descent rather than navigation home. A dead IMU or inadequate thrust cannot support a controlled landing. INAV's state-dependent fallback and low-battery warning cannot guarantee rescue. The supplied configuration does not add an untested automatic low-battery mission supervisor; monitor battery and command early RTH, then measure reserve. Verify DShot loss timeout on the actual ESC; IWDG reset is an additional CPU-hang backstop, not a substitute for rapid ESC stop behavior. Config saves and resets must remain disarmed.

## Waypoints after stable manual flight

Channel 5 arms. Channel 6 initially selects low ANGLE / middle ALT HOLD / high RTH. After acceptance of stable manual, altitude hold, heading/position hold and RTH, apply `waypoint_stage_ONLY_AFTER_MANUAL_FLIGHT.cli`; it changes the middle mode to NAV WP while high remains RTH. The files passed 51 commands through the actual INAV 9.1 CLI.

Fill `firmware/mission_template.json` with the real home and waypoint coordinates, and generate a reviewable mission file:

```sh
python tools/mission_compile.py firmware/mission_template.json firmware/my_reviewed_mission.cli
```

The generator validates 1–10 points, finite/in-range coordinates, radius ≤100 m about planned home, total horizontal path ≤300 m including return, altitude 5–20 m relative home and speed 0.5–1 m/s. RTH altitude must be 5–20 m and at least the highest waypoint; choose it only after reviewing actual obstacles. These bounds are **planning validation**, not an onboard geofence or obstacle avoidance system. Unknown site coordinates were left null rather than fabricated.

Output uses actual INAV `wp` encoding, saves the mission, requests terminal RTH/landing and includes readback. It never connects to a flight controller or arms. Check every coordinate, altitude, speed, final action and stored readback in Configurator; ensure actual arm-established home agrees with planned home. Loading on boot remains off. Test a very short mission with immediate manual/RTH override only after all physical flight gates pass. No terrain following, collision avoidance or verified autonomous landing accuracy is claimed.
