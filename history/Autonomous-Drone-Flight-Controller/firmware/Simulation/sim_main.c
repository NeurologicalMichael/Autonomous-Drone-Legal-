#include <stdio.h>
#include "pid.h"
#include "quad_x_mixer.h"

int main(void)
{
    const float dt = 0.001f;
    float roll = 0.25f;      /* synthetic initial disturbance, radians */
    float roll_rate = 0.0f;
    pid_controller_t pid;
    pid_initialize(&pid, 4.0f, 1.0f, 0.15f, -0.3f, 0.3f, -0.1f, 0.1f);

    FILE *log = fopen("simulation_log.csv", "w");
    if (!log) { perror("simulation_log.csv"); return 1; }
    fputs("time_s,roll_rad,roll_rate_rads,pid,m1,m2,m3,m4\n", log);
    for (unsigned step = 0; step < 5000U; ++step) {
        const float correction = pid_update(&pid, 0.0f, roll, dt);
        control_command_t command = {0.35f, correction, 0.0f, 0.0f};
        motor_commands_t motors = quad_x_mix(&command);
        /* Toy roll dynamics only; it verifies dataflow, not airframe fidelity. */
        const float wind = (step > 2000U && step < 2300U) ? 0.8f : 0.0f;
        const float acceleration = 8.0f * correction + wind - 1.5f * roll_rate;
        roll_rate += acceleration * dt;
        roll += roll_rate * dt;
        if ((step % 10U) == 0U)
            fprintf(log, "%.3f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f\n",
                    step * dt, roll, roll_rate, correction, motors.value[0],
                    motors.value[1], motors.value[2], motors.value[3]);
    }
    fclose(log);
    printf("Wrote simulation_log.csv; final roll = %.4f rad\n", roll);
    return (roll < 0.0f ? -roll : roll) < 0.1f ? 0 : 2;
}
