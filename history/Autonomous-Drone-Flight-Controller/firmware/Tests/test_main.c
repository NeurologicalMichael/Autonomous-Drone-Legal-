#include <stdio.h>
#include <stdlib.h>
#include "battery.h"
#include "board_config.h"
#include "flight_state_machine.h"
#include "pid.h"
#include "quad_x_mixer.h"

#define CHECK(x) do { if (!(x)) { fprintf(stderr, "FAIL %s:%d: %s\n", __FILE__, __LINE__, #x); exit(1); } } while (0)
static float absolute_value(float value) { return value < 0.0f ? -value : value; }
#define NEAR(a,b,e) CHECK(absolute_value((a)-(b)) <= (e))

static void test_battery(void)
{
    battery_config_t cfg = {BOARD_ADC_REFERENCE_VOLTS, BOARD_ADC_RESOLUTION_COUNTS,
        BOARD_VBAT_DIVIDER_HIGH_OHM, BOARD_VBAT_DIVIDER_LOW_OHM, 1.0f};
    NEAR(battery_adc_to_voltage(4095U, &cfg), 18.81f, 0.01f);
    NEAR(battery_adc_to_voltage(0U, &cfg), 0.0f, 0.001f);
}

static void test_pid(void)
{
    pid_controller_t pid;
    pid_initialize(&pid, 2.0f, 1.0f, 0.0f, -1.0f, 1.0f, -0.4f, 0.4f);
    for (int i = 0; i < 1000; ++i) (void)pid_update(&pid, 10.0f, 0.0f, 0.001f);
    CHECK(pid.integrator <= 0.4f);
    NEAR(pid_update(&pid, 10.0f, 0.0f, 0.001f), 1.0f, 0.0001f);
}

static void test_mixer(void)
{
    control_command_t c = {0.5f, 0.1f, 0.0f, 0.0f};
    motor_commands_t m = quad_x_mix(&c);
    NEAR(m.value[QUAD_X_FRONT_LEFT], 0.6f, 0.001f);
    NEAR(m.value[QUAD_X_FRONT_RIGHT], 0.4f, 0.001f);
    NEAR(m.value[QUAD_X_REAR_RIGHT], 0.4f, 0.001f);
    NEAR(m.value[QUAD_X_REAR_LEFT], 0.6f, 0.001f);
}

static void test_state_machine(void)
{
    flight_state_machine_t f;
    flight_state_machine_initialize(&f);
    CHECK(f.state == FLIGHT_STATE_BOOT);
    flight_state_machine_begin_sensor_init(&f);
    flight_state_machine_finish_sensor_init(&f, true);
    CHECK(f.state == FLIGHT_STATE_DISARMED);
    CHECK(!flight_state_machine_request_arm(&f));
    flight_state_machine_update_health(&f, true, true, false);
    CHECK(flight_state_machine_request_arm(&f));
    flight_state_machine_update_health(&f, false, true, false);
    CHECK(f.state == FLIGHT_STATE_FAILSAFE);
    CHECK((f.faults & FLIGHT_FAULT_IMU) != 0U);
}

int main(void)
{
    test_battery(); test_pid(); test_mixer(); test_state_machine();
    puts("All unit tests passed.");
    return 0;
}
