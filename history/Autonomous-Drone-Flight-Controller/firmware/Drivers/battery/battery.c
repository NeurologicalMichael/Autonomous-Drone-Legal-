#include "battery.h"

bool battery_config_is_valid(const battery_config_t *config)
{
    return config && config->adc_reference_v > 0.0f && config->adc_max_count > 0U &&
           config->divider_high_ohm >= 0.0f && config->divider_low_ohm > 0.0f &&
           config->calibration_scale > 0.0f;
}

float battery_adc_to_voltage(uint32_t adc_count, const battery_config_t *config)
{
    if (!battery_config_is_valid(config)) return 0.0f;
    if (adc_count > config->adc_max_count) adc_count = config->adc_max_count;
    const float pin_v = ((float)adc_count / (float)config->adc_max_count) * config->adc_reference_v;
    const float divider_ratio = (config->divider_high_ohm + config->divider_low_ohm) /
                                config->divider_low_ohm;
    return pin_v * divider_ratio * config->calibration_scale;
}
