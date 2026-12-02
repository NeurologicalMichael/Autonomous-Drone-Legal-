#include "flight_state_machine.h"

void flight_state_machine_initialize(flight_state_machine_t *m)
{
    if (!m) return;
    *m = (flight_state_machine_t){FLIGHT_STATE_BOOT, FLIGHT_FAULT_NONE, false, false, false};
}

void flight_state_machine_begin_sensor_init(flight_state_machine_t *m)
{
    if (m && m->state == FLIGHT_STATE_BOOT) m->state = FLIGHT_STATE_SENSOR_INIT;
}

void flight_state_machine_finish_sensor_init(flight_state_machine_t *m, bool success)
{
    if (!m || m->state != FLIGHT_STATE_SENSOR_INIT) return;
    m->imu_healthy = success;
    if (success) m->state = FLIGHT_STATE_DISARMED;
    else flight_state_machine_report_fault(m, FLIGHT_FAULT_IMU);
}

bool flight_state_machine_request_arm(flight_state_machine_t *m)
{
    if (!m || m->state != FLIGHT_STATE_DISARMED || m->faults != FLIGHT_FAULT_NONE ||
        !m->imu_healthy || !m->command_link_healthy || m->battery_critical) return false;
    m->state = FLIGHT_STATE_ARMED;
    return true;
}

void flight_state_machine_request_disarm(flight_state_machine_t *m)
{
    if (m && m->state == FLIGHT_STATE_ARMED) m->state = FLIGHT_STATE_DISARMED;
}

void flight_state_machine_report_fault(flight_state_machine_t *m, flight_fault_t fault)
{
    if (!m || fault == FLIGHT_FAULT_NONE) return;
    m->faults |= (uint32_t)fault;
    m->state = FLIGHT_STATE_FAILSAFE;
}

void flight_state_machine_update_health(flight_state_machine_t *m, bool imu_healthy,
                                        bool command_link_healthy, bool battery_critical)
{
    if (!m) return;
    m->imu_healthy = imu_healthy;
    m->command_link_healthy = command_link_healthy;
    m->battery_critical = battery_critical;
    if (m->state == FLIGHT_STATE_ARMED) {
        if (!imu_healthy) flight_state_machine_report_fault(m, FLIGHT_FAULT_IMU);
        else if (!command_link_healthy) flight_state_machine_report_fault(m, FLIGHT_FAULT_COMMAND_TIMEOUT);
        else if (battery_critical) flight_state_machine_report_fault(m, FLIGHT_FAULT_BATTERY_CRITICAL);
    }
}
