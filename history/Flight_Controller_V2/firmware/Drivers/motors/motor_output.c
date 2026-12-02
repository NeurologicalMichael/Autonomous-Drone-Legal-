#include "motor_output.h"
#include <string.h>

static const motor_commands_t safe_commands = {{0.0f, 0.0f, 0.0f, 0.0f}};

bool motor_output_create(motor_output_t *output, const motor_backend_t *backend)
{
    if (!output || !backend || !backend->initialize || !backend->write || !backend->disable)
        return false;
    memset(output, 0, sizeof(*output));
    output->backend = *backend;
    return true;
}

bool motor_output_initialize(motor_output_t *output)
{
    if (!output || !output->backend.initialize(output->backend.context)) return false;
    output->initialized = true;
    output->armed = false;
    return output->backend.write(&safe_commands, output->backend.context);
}

void motor_output_set_armed(motor_output_t *output, bool armed)
{
    if (!output || !output->initialized) return;
    output->armed = armed;
    if (!armed) (void)output->backend.write(&safe_commands, output->backend.context);
}

bool motor_output_write(motor_output_t *output, const motor_commands_t *commands)
{
    if (!output || !commands || !output->initialized) return false;
    if (!output->armed) return output->backend.write(&safe_commands, output->backend.context);
    motor_commands_t limited = *commands;
    for (unsigned i = 0; i < 4U; ++i) {
        if (limited.value[i] < 0.0f) limited.value[i] = 0.0f;
        if (limited.value[i] > 1.0f) limited.value[i] = 1.0f;
    }
    return output->backend.write(&limited, output->backend.context);
}

void motor_output_emergency_stop(motor_output_t *output)
{
    if (!output) return;
    output->armed = false;
    if (output->initialized) {
        (void)output->backend.write(&safe_commands, output->backend.context);
        output->backend.disable(output->backend.context);
    }
}
