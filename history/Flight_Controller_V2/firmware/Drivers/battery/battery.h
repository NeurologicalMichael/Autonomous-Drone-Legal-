#ifndef BATTERY_H
#define BATTERY_H

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    float adc_reference_v;
    uint32_t adc_max_count;
    float divider_high_ohm;
    float divider_low_ohm;
    float calibration_scale;
} battery_config_t;

bool battery_config_is_valid(const battery_config_t *config);
float battery_adc_to_voltage(uint32_t adc_count, const battery_config_t *config);

#endif
