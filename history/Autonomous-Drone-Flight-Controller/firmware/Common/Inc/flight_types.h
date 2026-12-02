#ifndef FLIGHT_TYPES_H
#define FLIGHT_TYPES_H

#include <stdbool.h>
#include <stdint.h>

typedef struct { float x, y, z; } vec3f_t;
typedef struct { float w, x, y, z; } quaternion_t;

typedef struct {
    vec3f_t accelerometer_mps2;
    vec3f_t gyroscope_rads;
    float temperature_c;
    uint64_t timestamp_us;
    bool valid;
} imu_sample_t;

typedef struct {
    quaternion_t attitude;
    vec3f_t body_rates_rads;
    uint64_t timestamp_us;
    bool valid;
} attitude_state_t;

typedef struct {
    double latitude_deg;
    double longitude_deg;
    float altitude_m;
    float ground_speed_mps;
    float course_deg;
    uint8_t satellites;
    uint64_t timestamp_us;
    bool fix_valid;
} gps_fix_t;

typedef struct {
    vec3f_t position_ned_m;
    vec3f_t velocity_ned_mps;
    uint64_t timestamp_us;
    bool valid;
} navigation_state_t;

typedef struct {
    float throttle; /* [0, 1] */
    float roll;     /* [-1, 1] */
    float pitch;    /* [-1, 1] */
    float yaw;      /* [-1, 1] */
} control_command_t;

typedef struct {
    float value[4]; /* MOTOR1..MOTOR4, each [0, 1] */
} motor_commands_t;

typedef struct {
    float voltage_v;
    float current_a; /* NAN until a current sensor is added. */
    uint64_t timestamp_us;
    bool valid;
} battery_state_t;

#endif
