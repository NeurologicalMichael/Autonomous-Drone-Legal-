#include "icm20602.h"
#include <string.h>

#define REG_SMPLRT_DIV       0x19U
#define REG_CONFIG           0x1AU
#define REG_GYRO_CONFIG      0x1BU
#define REG_ACCEL_CONFIG     0x1CU
#define REG_ACCEL_CONFIG2    0x1DU
#define REG_ACCEL_XOUT_H     0x3BU
#define REG_PWR_MGMT_1       0x6BU
#define REG_PWR_MGMT_2       0x6CU
#define REG_WHO_AM_I         0x75U
#define SPI_READ_BIT         0x80U
#define GRAVITY_MPS2         9.80665f
#define DEG_TO_RAD           0.01745329251994329577f

static int16_t be_i16(const uint8_t *p)
{
    return (int16_t)(((uint16_t)p[0] << 8U) | p[1]);
}

bool icm20602_create(icm20602_t *device, const icm20602_bus_t *bus)
{
    if (!device || !bus || !bus->spi_transfer || !bus->chip_select || !bus->delay_ms)
        return false;
    memset(device, 0, sizeof(*device));
    device->bus = *bus;
    return true;
}

bool icm20602_read_register(icm20602_t *device, uint8_t reg, uint8_t *value)
{
    uint8_t tx[2] = {(uint8_t)(reg | SPI_READ_BIT), 0U};
    uint8_t rx[2] = {0U, 0U};
    if (!device || !value) return false;
    device->bus.chip_select(true, device->bus.context);
    const bool ok = device->bus.spi_transfer(tx, rx, sizeof(tx), device->bus.context);
    device->bus.chip_select(false, device->bus.context);
    if (ok) *value = rx[1];
    return ok;
}

bool icm20602_write_register(icm20602_t *device, uint8_t reg, uint8_t value)
{
    uint8_t tx[2] = {(uint8_t)(reg & ~SPI_READ_BIT), value};
    uint8_t rx[2] = {0U, 0U};
    if (!device) return false;
    device->bus.chip_select(true, device->bus.context);
    const bool ok = device->bus.spi_transfer(tx, rx, sizeof(tx), device->bus.context);
    device->bus.chip_select(false, device->bus.context);
    return ok;
}

bool icm20602_check_identity(icm20602_t *device)
{
    uint8_t identity = 0U;
    return icm20602_read_register(device, REG_WHO_AM_I, &identity) &&
           identity == ICM20602_WHO_AM_I_EXPECTED;
}

bool icm20602_initialize(icm20602_t *device)
{
    if (!device || !icm20602_check_identity(device)) return false;
    /* Reset first; wait because SPI access is invalid while the reset completes. */
    if (!icm20602_write_register(device, REG_PWR_MGMT_1, 0x80U)) return false;
    device->bus.delay_ms(100U, device->bus.context);
    /* Auto-select the best clock, enable all axes, and configure conservative ranges. */
    if (!icm20602_write_register(device, REG_PWR_MGMT_1, 0x01U) ||
        !icm20602_write_register(device, REG_PWR_MGMT_2, 0x00U) ||
        !icm20602_write_register(device, REG_CONFIG, 0x01U) ||
        !icm20602_write_register(device, REG_SMPLRT_DIV, 0x00U) ||
        !icm20602_write_register(device, REG_GYRO_CONFIG, 0x18U) || /* +/-2000 dps */
        !icm20602_write_register(device, REG_ACCEL_CONFIG, 0x10U) || /* +/-8 g */
        !icm20602_write_register(device, REG_ACCEL_CONFIG2, 0x01U)) return false;
    device->gyro_lsb_per_dps = 16.4f;
    device->accel_lsb_per_g = 4096.0f;
    device->initialized = true;
    return true;
}

bool icm20602_read_sample(icm20602_t *device, uint64_t timestamp_us,
                          imu_sample_t *sample)
{
    uint8_t tx[15] = {0U};
    uint8_t rx[15] = {0U};
    if (!device || !sample || !device->initialized) return false;
    tx[0] = (uint8_t)(REG_ACCEL_XOUT_H | SPI_READ_BIT);
    device->bus.chip_select(true, device->bus.context);
    const bool ok = device->bus.spi_transfer(tx, rx, sizeof(tx), device->bus.context);
    device->bus.chip_select(false, device->bus.context);
    if (!ok) { sample->valid = false; return false; }

    sample->accelerometer_mps2.x = be_i16(&rx[1]) * GRAVITY_MPS2 / device->accel_lsb_per_g;
    sample->accelerometer_mps2.y = be_i16(&rx[3]) * GRAVITY_MPS2 / device->accel_lsb_per_g;
    sample->accelerometer_mps2.z = be_i16(&rx[5]) * GRAVITY_MPS2 / device->accel_lsb_per_g;
    sample->temperature_c = be_i16(&rx[7]) / 326.8f + 25.0f;
    sample->gyroscope_rads.x = be_i16(&rx[9]) * DEG_TO_RAD / device->gyro_lsb_per_dps - device->gyro_bias_rads.x;
    sample->gyroscope_rads.y = be_i16(&rx[11]) * DEG_TO_RAD / device->gyro_lsb_per_dps - device->gyro_bias_rads.y;
    sample->gyroscope_rads.z = be_i16(&rx[13]) * DEG_TO_RAD / device->gyro_lsb_per_dps - device->gyro_bias_rads.z;
    sample->timestamp_us = timestamp_us;
    sample->valid = true;
    return true;
}

void icm20602_set_gyro_bias(icm20602_t *device, vec3f_t bias_rads)
{
    if (device) device->gyro_bias_rads = bias_rads;
}
