#ifndef ICM20602_H
#define ICM20602_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include "flight_types.h"

#define ICM20602_WHO_AM_I_EXPECTED 0x12U

typedef bool (*icm20602_spi_transfer_fn)(const uint8_t *tx, uint8_t *rx,
                                         size_t length, void *context);
typedef void (*icm20602_chip_select_fn)(bool selected, void *context);
typedef void (*icm20602_delay_ms_fn)(uint32_t milliseconds, void *context);

typedef struct {
    icm20602_spi_transfer_fn spi_transfer;
    icm20602_chip_select_fn chip_select;
    icm20602_delay_ms_fn delay_ms;
    void *context;
} icm20602_bus_t;

typedef struct {
    icm20602_bus_t bus;
    float gyro_lsb_per_dps;
    float accel_lsb_per_g;
    vec3f_t gyro_bias_rads;
    bool initialized;
} icm20602_t;

bool icm20602_create(icm20602_t *device, const icm20602_bus_t *bus);
bool icm20602_read_register(icm20602_t *device, uint8_t reg, uint8_t *value);
bool icm20602_write_register(icm20602_t *device, uint8_t reg, uint8_t value);
bool icm20602_check_identity(icm20602_t *device);
bool icm20602_initialize(icm20602_t *device);
bool icm20602_read_sample(icm20602_t *device, uint64_t timestamp_us,
                          imu_sample_t *sample);
void icm20602_set_gyro_bias(icm20602_t *device, vec3f_t bias_rads);

#endif
