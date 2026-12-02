#include "quad_x_mixer.h"

static float clamp01(float value)
{
    return value < 0.0f ? 0.0f : (value > 1.0f ? 1.0f : value);
}

motor_commands_t quad_x_mix(const control_command_t *c)
{
    motor_commands_t m = {{0.0f, 0.0f, 0.0f, 0.0f}};
    if (!c) return m;
    /* Assumed rotation: FL/RR CCW, FR/RL CW. Verify before powered testing. */
    m.value[QUAD_X_FRONT_LEFT]  = clamp01(c->throttle + c->roll - c->pitch - c->yaw);
    m.value[QUAD_X_FRONT_RIGHT] = clamp01(c->throttle - c->roll - c->pitch + c->yaw);
    m.value[QUAD_X_REAR_RIGHT]  = clamp01(c->throttle - c->roll + c->pitch - c->yaw);
    m.value[QUAD_X_REAR_LEFT]   = clamp01(c->throttle + c->roll + c->pitch + c->yaw);
    return m;
}
