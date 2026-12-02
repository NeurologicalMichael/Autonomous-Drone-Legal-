#include "pid.h"

static float clampf(float value, float low, float high)
{
    return value < low ? low : (value > high ? high : value);
}

void pid_initialize(pid_controller_t *pid, float kp, float ki, float kd,
                    float output_min, float output_max,
                    float integrator_min, float integrator_max)
{
    if (!pid) return;
    *pid = (pid_controller_t){kp, ki, kd, output_min, output_max,
                              integrator_min, integrator_max, 0.0f, 0.0f, false};
}

void pid_reset(pid_controller_t *pid)
{
    if (!pid) return;
    pid->integrator = 0.0f;
    pid->previous_measurement = 0.0f;
    pid->has_previous_measurement = false;
}

float pid_update(pid_controller_t *pid, float setpoint, float measurement, float dt_s)
{
    if (!pid || dt_s <= 0.0f) return 0.0f;
    const float error = setpoint - measurement;
    const float derivative = pid->has_previous_measurement ?
        -(measurement - pid->previous_measurement) / dt_s : 0.0f;
    const float candidate_i = clampf(pid->integrator + pid->ki * error * dt_s,
                                     pid->integrator_min, pid->integrator_max);
    const float without_i = pid->kp * error + pid->kd * derivative;
    const float candidate_output = without_i + candidate_i;
    /* Conditional integration prevents winding farther into output saturation. */
    if ((candidate_output <= pid->output_max || error < 0.0f) &&
        (candidate_output >= pid->output_min || error > 0.0f))
        pid->integrator = candidate_i;
    pid->previous_measurement = measurement;
    pid->has_previous_measurement = true;
    return clampf(without_i + pid->integrator, pid->output_min, pid->output_max);
}
