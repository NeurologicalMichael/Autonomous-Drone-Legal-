/* Custom revision B controller. GPL-3.0-or-later, see INAV LICENSE. */
#pragma once
#define TARGET_BOARD_IDENTIFIER "LD45"
#define USBD_PRODUCT_STRING "LARGERDRONEF405 revision B BENCH"
/* This build cannot arm. Remove only after the documented physical gates. */
#define LARGERDRONE_BENCH_BUILD
#define LED0 PB8
#define USE_SPI
#define USE_SPI_DEVICE_1
#define SPI1_SCK_PIN PA5
#define SPI1_MISO_PIN PA6
#define SPI1_MOSI_PIN PA7
/* INAV MPU6500 driver explicitly recognizes ICM20602 WHO_AM_I. */
#define USE_IMU_MPU6500
#define MPU6500_SPI_BUS BUS_SPI1
#define MPU6500_CS_PIN PA4
/* Provisional reference orientation. Six-axis physical verification required. */
#define IMU_MPU6500_ALIGN CW0_DEG
#define USE_EXTI
#define GYRO_INT_EXTI PC4
#define USE_MPU_DATA_READY_SIGNAL
#define USE_I2C
#define USE_I2C_DEVICE_1
#define I2C1_SCL PB6
#define I2C1_SDA PB7
#define USE_BARO
#define USE_BARO_BMP280
#define BARO_I2C_BUS BUS_I2C1
#define USE_MAG
#define USE_MAG_ALL
#define MAG_I2C_BUS BUS_I2C1
#define USB_IO
#define USE_VCP
#define VBUS_SENSING_ENABLED
#define VBUS_SENSING_PIN PA9
#define USE_UART2
#define UART2_TX_PIN PA2
#define UART2_RX_PIN PA3
#define USE_UART3
#define UART3_TX_PIN PB10
#define UART3_RX_PIN PB11
#define SERIAL_PORT_COUNT 3
#define DEFAULT_RX_TYPE RX_TYPE_SERIAL
#define SERIALRX_PROVIDER SERIALRX_IBUS
#define SERIALRX_UART SERIAL_PORT_USART3
#define GPS_UART SERIAL_PORT_USART2
#define USE_ADC
#define ADC_INSTANCE ADC1
#define ADC1_DMA_STREAM DMA2_Stream0
#define ADC_CHANNEL_1_PIN PC0
#define VBAT_ADC_CHANNEL ADC_CHN_1
#define VBAT_SCALE_DEFAULT 570
#define DEFAULT_FEATURES (FEATURE_VBAT | FEATURE_GPS)
#define USE_DSHOT
#define USE_SERIAL_4WAY_BLHELI_INTERFACE
#define TARGET_IO_PORTA 0xffff
#define TARGET_IO_PORTB 0xffff
#define TARGET_IO_PORTC 0xffff
#define TARGET_IO_PORTD 0x0004
#define MAX_PWM_OUTPUT_PORTS 4
