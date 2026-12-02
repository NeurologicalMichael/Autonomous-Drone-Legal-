#ifndef MOTOR_OUTPUT_H
#define MOTOR_OUTPUT_H

#include <stdbool.h>
#include "flight_types.h"

typedef bool (*motor_backend_initialize_fn)(void *context);
typedef bool (*motor_backend_write_fn)(const motor_commands_t *commands, void *context);
typedef void (*motor_backend_disable_fn)(void *context);

typedef struct {
    motor_backend_initialize_fn initialize;
    motor_backend_write_fn write;
    motor_backend_disable_fn disable;
    void *context;
} motor_backend_t;

typedef struct {
    motor_backend_t backend;
    bool initialized;
    bool armed;
} motor_output_t;

bool motor_output_create(motor_output_t *output, const motor_backend_t *backend);
bool motor_output_initialize(motor_output_t *output);
void motor_output_set_armed(motor_output_t *output, bool armed);
bool motor_output_write(motor_output_t *output, const motor_commands_t *commands);
void motor_output_emergency_stop(motor_output_t *output);

#endif
