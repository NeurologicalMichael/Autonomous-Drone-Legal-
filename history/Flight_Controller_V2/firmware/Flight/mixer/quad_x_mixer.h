#ifndef QUAD_X_MIXER_H
#define QUAD_X_MIXER_H

#include "flight_types.h"

/* Motor order and rotation must be verified against the physical airframe. */
typedef enum {
    QUAD_X_FRONT_LEFT = 0,
    QUAD_X_FRONT_RIGHT = 1,
    QUAD_X_REAR_RIGHT = 2,
    QUAD_X_REAR_LEFT = 3
} quad_x_motor_t;

motor_commands_t quad_x_mix(const control_command_t *command);

#endif
