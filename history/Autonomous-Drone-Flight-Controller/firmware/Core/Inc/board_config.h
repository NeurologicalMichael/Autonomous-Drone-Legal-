#ifndef BOARD_CONFIG_H
#define BOARD_CONFIG_H

/*
 * Single source of truth for the custom PCB assignment. GPIO port symbols are
 * deliberately not defined here: Cube-generated HAL code should use the names
 * below to configure the corresponding pins.
 */

#define BOARD_HSE_HZ                    12000000UL
#define BOARD_SYSCLK_TARGET_HZ         168000000UL

/* SPI1 / ICM-20602 */
#define BOARD_IMU_SPI_INSTANCE          1U
#define BOARD_IMU_SCK_PORT              'A'
#define BOARD_IMU_SCK_PIN               5U
#define BOARD_IMU_MISO_PORT             'A'
#define BOARD_IMU_MISO_PIN              6U
#define BOARD_IMU_MOSI_PORT             'A'
#define BOARD_IMU_MOSI_PIN              7U
#define BOARD_IMU_CS_PORT               'A'
#define BOARD_IMU_CS_PIN                4U
#define BOARD_IMU_INT_PORT              'C'
#define BOARD_IMU_INT_PIN               4U

/* TIM3 motor outputs */
#define BOARD_MOTOR_TIMER_INSTANCE      3U
#define BOARD_MOTOR_1_PORT              'B'
#define BOARD_MOTOR_1_PIN               4U
#define BOARD_MOTOR_1_CHANNEL           1U
#define BOARD_MOTOR_2_PORT              'B'
#define BOARD_MOTOR_2_PIN               5U
#define BOARD_MOTOR_2_CHANNEL           2U
#define BOARD_MOTOR_3_PORT              'B'
#define BOARD_MOTOR_3_PIN               0U
#define BOARD_MOTOR_3_CHANNEL           3U
#define BOARD_MOTOR_4_PORT              'B'
#define BOARD_MOTOR_4_PIN               1U
#define BOARD_MOTOR_4_CHANNEL           4U

/* USART2 GPS */
#define BOARD_GPS_UART_INSTANCE         2U
#define BOARD_GPS_TX_PORT               'A'
#define BOARD_GPS_TX_PIN                2U
#define BOARD_GPS_RX_PORT               'A'
#define BOARD_GPS_RX_PIN                3U

/* USB OTG FS */
#define BOARD_USB_DM_PORT               'A'
#define BOARD_USB_DM_PIN                11U
#define BOARD_USB_DP_PORT               'A'
#define BOARD_USB_DP_PIN                12U

/* Battery ADC: BAT_RAW -> 47k -> PC0 -> 10k -> GND. */
#define BOARD_VBAT_ADC_CHANNEL          10U
#define BOARD_VBAT_PORT                 'C'
#define BOARD_VBAT_PIN                  0U
#define BOARD_VBAT_DIVIDER_HIGH_OHM     47000.0f
#define BOARD_VBAT_DIVIDER_LOW_OHM      10000.0f
#define BOARD_VBAT_FILTER_CAP_F         100.0e-9f
#define BOARD_ADC_RESOLUTION_COUNTS     4095U
/* Verify VDDA on assembled hardware or measure it using VREFINT. */
#define BOARD_ADC_REFERENCE_VOLTS       3.3f

/* Status LED is active high: PB8 -> resistor -> LED -> GND. */
#define BOARD_STATUS_LED_PORT           'B'
#define BOARD_STATUS_LED_PIN            8U
#define BOARD_STATUS_LED_ACTIVE_HIGH    1U

/* SWD pins are reserved and must not be reassigned in the .ioc. */
#define BOARD_SWDIO_PORT                'A'
#define BOARD_SWDIO_PIN                 13U
#define BOARD_SWCLK_PORT                'A'
#define BOARD_SWCLK_PIN                 14U

/* Bring-up defaults. Verify the ESC's accepted pulse range before enabling it. */
#define BOARD_MOTOR_PWM_RATE_HZ         400U
#define BOARD_MOTOR_PWM_DISARMED_US     1000U
#define BOARD_MOTOR_PWM_MIN_US          1000U
#define BOARD_MOTOR_PWM_MAX_US          2000U

#endif
