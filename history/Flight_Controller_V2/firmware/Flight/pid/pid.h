#ifndef PID_H
#define PID_H

#include <stdbool.h>

typedef struct {
    float kp, ki, kd;
    float output_min, output_max;
    float integrator_min, integrator_max;
    float integrator;
    float previous_measurement;
    bool has_previous_measurement;
} pid_controller_t;

void pid_initialize(pid_controller_t *pid, float kp, float ki, float kd,
                    float output_min, float output_max,
                    float integrator_min, float integrator_max);
void pid_reset(pid_controller_t *pid);
float pid_update(pid_controller_t *pid, float setpoint, float measurement, float dt_s);

#endif
