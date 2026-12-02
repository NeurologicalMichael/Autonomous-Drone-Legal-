#ifndef FLIGHT_STATE_MACHINE_H
#define FLIGHT_STATE_MACHINE_H

#include <stdbool.h>
#include <stdint.h>

typedef enum {
    FLIGHT_STATE_BOOT,
    FLIGHT_STATE_SENSOR_INIT,
    FLIGHT_STATE_DISARMED,
    FLIGHT_STATE_ARMED,
    FLIGHT_STATE_FAILSAFE
} flight_state_t;

typedef enum {
    FLIGHT_FAULT_NONE = 0,
    FLIGHT_FAULT_IMU = 1U << 0,
    FLIGHT_FAULT_COMMAND_TIMEOUT = 1U << 1,
    FLIGHT_FAULT_BATTERY_CRITICAL = 1U << 2,
    FLIGHT_FAULT_MOTOR_OUTPUT = 1U << 3
} flight_fault_t;

typedef struct {
    flight_state_t state;
    uint32_t faults;
    bool imu_healthy;
    bool command_link_healthy;
    bool battery_critical;
} flight_state_machine_t;

void flight_state_machine_initialize(flight_state_machine_t *machine);
void flight_state_machine_begin_sensor_init(flight_state_machine_t *machine);
void flight_state_machine_finish_sensor_init(flight_state_machine_t *machine, bool success);
bool flight_state_machine_request_arm(flight_state_machine_t *machine);
void flight_state_machine_request_disarm(flight_state_machine_t *machine);
void flight_state_machine_update_health(flight_state_machine_t *machine,
                                        bool imu_healthy,
                                        bool command_link_healthy,
                                        bool battery_critical);
void flight_state_machine_report_fault(flight_state_machine_t *machine,
                                       flight_fault_t fault);

#endif
