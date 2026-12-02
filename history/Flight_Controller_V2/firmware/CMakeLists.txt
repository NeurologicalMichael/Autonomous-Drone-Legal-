cmake_minimum_required(VERSION 3.16)
project(custom_quadcopter C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)

add_library(flight_core
    Drivers/imu/icm20602.c
    Drivers/motors/motor_output.c
    Drivers/battery/battery.c
    Flight/pid/pid.c
    Flight/mixer/quad_x_mixer.c
    Flight/failsafe/flight_state_machine.c)

target_include_directories(flight_core PUBLIC
    Common/Inc
    Core/Inc
    Drivers/imu
    Drivers/motors
    Drivers/battery
    Flight/pid
    Flight/mixer
    Flight/failsafe)

if(MSVC)
    target_compile_options(flight_core PRIVATE /W4)
else()
    target_compile_options(flight_core PRIVATE -Wall -Wextra -Wpedantic)
endif()

add_executable(unit_tests Tests/test_main.c)
add_executable(flight_sim Simulation/sim_main.c)
target_link_libraries(unit_tests PRIVATE flight_core)
target_link_libraries(flight_sim PRIVATE flight_core)

enable_testing()
add_test(NAME unit_tests COMMAND unit_tests)
