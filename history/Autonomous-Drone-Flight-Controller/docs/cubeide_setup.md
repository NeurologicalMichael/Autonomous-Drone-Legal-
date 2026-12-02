# STM32CubeIDE and `.ioc` setup

Create a new STM32 project for the **STM32F405RGT6 (LQFP64)**. Preserve the pin
assignments in `Core/Inc/board_config.h`; do not select a commercial board target.

## Clock configuration

Set RCC High Speed Clock to **Crystal/Ceramic Resonator** and HSE to **12 MHz**.
For a 168 MHz SYSCLK, use PLLM=12, PLLN=336, PLLP=2, PLLQ=7. This produces:

- PLL input: 12 MHz / 12 = 1 MHz
- VCO: 1 MHz × 336 = 336 MHz
- SYSCLK: 336 MHz / 2 = 168 MHz
- USB clock: 336 MHz / 7 = 48 MHz

Set AHB to /1 (168 MHz), APB1 to /4 (42 MHz), and APB2 to /2 (84 MHz). CubeIDE
should select the correct voltage scale and flash latency. Confirm the clock tree
shows no errors. Keep CSS disabled for first bring-up unless a tested clock-failure
handler is installed.

## Pins and peripherals

- **SYS:** Serial Wire debug. PA13/PA14 remain SWDIO/SWCLK.
- **GPIO PB8:** output push-pull, low initial level, label `STATUS_LED`.
- **GPIO PA4:** output push-pull, high initial level, label `IMU_CS` (inactive high).
- **GPIO PC4:** external interrupt input, rising edge initially, label `IMU_INT`.
- **SPI1:** full duplex master on PA5/PA6/PA7, 8-bit, MSB first, software NSS.
  ICM-20602 uses SPI mode 0 or 3; begin with CPOL low/CPHA first edge. Select a
  prescaler that stays within the data-sheet SPI limit during bring-up (for an
  84 MHz SPI1 kernel clock, /16 gives 5.25 MHz). Verify the exact allowed speed
  and mode against the component revision's data sheet before increasing it.
- **USART2:** asynchronous TX/RX on PA2/PA3. Make baud rate a project constant;
  the external GPS module's default is unknown. Start RX with circular DMA plus
  UART idle-line detection so parsing never blocks the control loop.
- **ADC1 IN10:** PC0, 12-bit conversion. Use a long sampling time because the
  divider's Thevenin resistance is about 8.25 kOhm. Trigger around 10 Hz from a
  timer or scheduler; DMA is optional for one channel. Average/filter readings.
- **TIM3 PWM Generation CH1–CH4:** PB4/PB5/PB0/PB1. Note that PB4 defaults to a
  JTAG function; choosing Serial Wire (not full JTAG) frees it. Configure a 1 MHz
  timer counter tick so compare values are pulse widths in microseconds. At an
  84 MHz TIM3 timer clock, prescaler=83. For 400 Hz PWM, period=2499. Start every
  channel at 1000 us, and do not start/update active outputs before the safety
  layer explicitly permits it. Verify the ESC's PWM rate and pulse range.
- **USB_OTG_FS:** Device Only on PA11/PA12, middleware USB Device / CDC class.
  USB requires the exact 48 MHz PLLQ clock calculated above. The custom PCB USB
  connector, VBUS sensing arrangement, ESD, and D+/D- routing were not specified;
  configure VBUS sensing only after checking the schematic.

## Firmware integration

CubeMX-generated files remain under `Core`/`USB_DEVICE`; keep custom modules in
their own folders and add their include paths to the project. Implement a thin
adapter that maps `icm20602_bus_t` callbacks to `HAL_SPI_TransmitReceive`, PA4
chip-select writes, and a bring-up delay. Likewise, implement a PWM backend that
maps each normalized `[0,1]` command to the verified pulse range. Keeping these
adapters outside the portable modules prevents HAL dependencies from entering
host tests.

Use a hardware timer to establish a 1 kHz control tick, but keep its ISR short:
record/wake the pending loop work and return. Prefer SPI DMA or a bounded transfer;
do estimation and control in the main scheduler context. GPS parsing and USB CDC
must never block this loop.

## Values that still require verification

- GPS module, baud rate, voltage compatibility, update rate, and message set.
- ESC input protocol, PWM pulse range/rate, motor numbering, and rotation direction.
- Exact IMU orientation on the PCB; add an axis-remap matrix after checking layout.
- ICM-20602 SPI electrical/timing limits and interrupt polarity from the selected
  part's current data sheet.
- USB connector/VBUS sensing hardware.
- Actual VDDA/divider tolerances; calibrate voltage against a trusted meter and,
  preferably, compensate VDDA with the MCU's internal VREFINT channel.
- Battery warning/critical thresholds; these depend on cell count policy and load.
- Command-link hardware/protocol. No receiver was specified, so arming cannot yet
  receive a real operator command.

## Recommended next increment

Generate the CubeIDE project and add the thin HAL adapters. Then run, in order,
an LED clock sanity test, USB CDC log test, ICM WHO_AM_I transaction, stationary
raw IMU streaming, ADC measurement calibration, GPS byte capture/NMEA parser, and
motor PWM observation with an oscilloscope and props removed. After those signals
are proven, implement stationary gyro/accelerometer calibration and a portable
quaternion Mahony estimator with recorded-data tests before adding rate control.
