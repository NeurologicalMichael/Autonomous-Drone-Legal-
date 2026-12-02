# Physical acceptance checklist and software evidence

Record the board/ESC/RX/GPS revisions, date, operator, instrument and measured result at each gate. A failed or UNKNOWN result prevents progressing to its dependent stage. Every initial ESC test uses **no propellers**. The included BENCH binary cannot arm; deliberate Configurator motor tests remain possible.

| Gate, in required order | Acceptance / record |
|---|---|
| 1. Manufacturing review | Vendor DFM approves four-layer dimensions, plated slots, copper clearances, stack/USB target, exact MPNs, effective LDO capacitors and assembly rotations. Store quote and accepted stack. |
| 2. Unpowered board | No bridged pins/incorrect parts; isolated USB VBUS and FC 5 V; expected divider 47 kΩ/10 kΩ; no rail short. Record actual resistances and connector continuity. |
| 3. Current-limited power | FC only, no GPS/RX/ESC; supply regulated 5 V. Start with a low current limit and raise only while observing behavior. MCU/IMU rail within their common allowed range (target 3.3 V, practical bench band 3.2–3.4 V); measure current, ripple and component temperature. Reject unexplained current/ripple/heating. |
| 4. Power sequencing | Test off, 5 V only, USB only, 5 V+USB, USB unplug/replug, reset, and current-limited raw-sense-present/5 V-loss. No unintended rail powering or unsafe motor output. Resolve measured ADC injection/backpower behavior before using raw sensing. |
| 5. SWD/LED/reset | Verify MCU identity, flash/readback bench firmware, target voltage/pinout, reset, BOOT0, PB8 LED. Probe cannot feed target through signal pins. |
| 6. HSE/timing | Verify 12 MHz startup across power cycles, 168 MHz core and 48 MHz USB assumptions through appropriate clock measurement/debug; measure crystal drive/frequency with a suitable low-loading technique. Verify scheduler/gyro timing and no excessive task load. |
| 7. USB | Enumerate with external 5 V and host VBUS; remain detached without VBUS. Repeat plug/unplug/reset/power-order matrix; verify stable MSP/CLI and no unpowered backfeed. |
| 8. IMU identity/raw data | WHO_AM_I 0x12; stationary gyro near zero, plausible accelerometer magnitude, clean SPI/interrupt timing. Signed roll/pitch/yaw motions and all six gravity orientations must match displayed body motion. Record final sensor transform; change provisional CW0 only from evidence. |
| 9. ADC | Check indicated battery voltage against a meter at multiple values spanning the actual 4S range. Calibrate scale, determine cell count and demonstrate warning/critical thresholds without using a dangerously depleted pack. |
| 10. BME/compass | Detect BME ID 0x60 / address 0x76, plausible pressure/height response; pressure vent free. Confirm compass actual ID, I²C levels ≤3.3 V, signed heading, calibration and interference with powered motors. Missing/invalid navigation sensors prevent mission operation. |
| 11. GPS | Confirm actual module, voltage/UART levels, UBX data, position near known location, satellite/fix quality and update rate. Verify home establishment, loss/recovery and no stale fixes treated as current. |
| 12. Motor signals — scope only | Before ESC power, verify J3 pin/channel mapping, reset/disarmed stop, DShot300 bit timing/checksum, order, no reversed/3D configuration and no signal when disabled. Confirm actual firmware target/version supports the chosen protocol. |
| 13. ESC/motors — no props | Lowest useful deliberate test command, each correct physical motor/channel/direction; shutdown on test end, FC reset, FC signal loss, power loss, USB disconnect and host COM-port close. Reconnecting USB must not resume a prior test command. Capture **actual** ESC timeout; DShot protocol support alone does not prove safe loss behavior. |
| 14. Calibration/estimator | Stable gyro calibration and six-face accelerometer calibration; attitude returns correctly after movement, no growing bias. Reject reversed corrections. Confirm barometer/heading valid before altitude/position control. |
| 15. Command link | AETR controls follow expected stick axes and endpoints, low throttle permits arm request only, ch5 explicit arm and ch6 ANGLE/ALT HOLD/RTH. Neutral/reasonable inputs required. Bench build refuses all arm requests including emergency overrides. |
| 16. Link/failure injections | Turn transmitter off; actual iBUS output must cease or become recognized invalid input; timeout must enter configured failsafe. Also test receiver unplug, GPS disconnect/stale data, invalid IMU/altitude and low battery. Record actual state/outputs. Held valid iBUS is failure, not a pass. |
| 17. Watchdog | With no ESC/props, halt normal scheduler execution using debugger/test harness and confirm independent reset. Freeze system tick while polling; watchdog must expire. Measure actual LSI interval. Boot/reset and disarmed config save must complete reliably under watchdog. Reset leaves outputs stopped; verify rapid ESC timeout separately. |
| 18. Firmware acceptance | Record final pinmap, signed IMU/compass alignment, selected ESC revision/protocol, calibrated ADC, receiver failsafe and timing. Only now remove the bench macro in a new source revision, update product string, rebuild, archive hashes, and repeat arming/negative-condition/output tests. Do not bypass permanent health guards. |
| 19. Mechanical/thrust acceptance | Actual print masses, AUW ≤450 g, centered CG, prop/connector clearance, motor screw insertion, joint tightness, no excessive arm deflection. Proper fixture shows total static thrust ≥2× AUW at usable battery voltage; record currents, sag and temperatures. |
| 20. Restrained and manual flight | Inspect vibration/gyro traces, tune gains and filters conservatively, verify corrective motor response, disarm/manual override and stable controlled hover. Printed-arm resonance must be resolved before autonomy. |
| 21. Altitude/heading/position/RTH | Verify safe transitions and controlled hover/return/landing at the actual site, with working manual override and battery reserve. RTH altitude reviewed for obstacles; GPS/compass validity maintained. |
| 22. Initial waypoint | Supply real coordinates, generate bounded plan, upload/read back and verify home/relative heights/end action. NAV WP only after all earlier gates. Short route at 0.5–1 m/s, manual/RTH override ready; expand only after observed reliable operation. |

## Completed software/artifact checks

- ERC and DRC including schematic parity: zero issues, no ignored checks/exclusions. Independent netlist/reference/critical-route audit passes.
- Frame STEP: five valid solids. Five original STLs: watertight. Envelope collision and M2 shaft checks pass; sliced mass is an estimate.
- ARM bench target links and exports; program/RAM use within configured regions. Source guard and binary provenance are recorded.
- 41 active upstream host tests pass. They do not include upstream tests disabled as `.cc.txt` and do not validate this airframe's gains.
- 10 real SITL tests pass: startup disarmed/zero motor commands, MSP handshake, malformed mission rejection, waypoint round-trip, validity/count, save/load persistence, bad checksum handling, no-fix reporting and no autoarm after mission upload.
- 51 configuration commands accepted by the real INAV 9.1 CLI.
- Eight mission compiler tests pass; 1,001-point motor codec sweep covers disarmed stop, invalid finite/range cases, endpoints, monotonicity and excluded DShot command values.
- The actual target watchdog code passes a host register-mock test covering bounded initialization failures, register setup, reload cadence, frozen-tick refusal and unsigned timer wrap. This does not prove physical LSI timing or reset behavior.

No physical bench measurements, aerodynamic simulation, restrained flight, manual flight or autonomous flight were performed. Blank physical results are **UNKNOWN / NEEDS VERIFICATION**, never assumed passes.
