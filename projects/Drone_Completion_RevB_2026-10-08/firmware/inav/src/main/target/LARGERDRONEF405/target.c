/* GPL-3.0-or-later. Logical outputs follow J3 pins 1,2,3,4; pin 5 is GND. */
#include <stdbool.h>
#include <platform.h>
#include "drivers/io.h"
#include "drivers/pwm_mapping.h"
#include "drivers/timer.h"
#include "drivers/time.h"
#include "watchdog.h"
timerHardware_t timerHardware[] = {
    DEF_TIM(TIM3, CH1, PB4, TIM_USE_OUTPUT_AUTO, 0, 0),
    DEF_TIM(TIM3, CH2, PB5, TIM_USE_OUTPUT_AUTO, 0, 0),
    DEF_TIM(TIM3, CH3, PB0, TIM_USE_OUTPUT_AUTO, 0, 0),
    DEF_TIM(TIM3, CH4, PB1, TIM_USE_OUTPUT_AUTO, 0, 0),
};
const int timerHardwareCount = sizeof(timerHardware) / sizeof(timerHardware[0]);

static bool watchdogStarted;
static uint32_t watchdogLastKickMs;

void largerdroneWatchdogStart(void)
{
    /* Start after initialization. /256 and reload 1023 give 8.192 s at
     * nominal 32 kHz LSI; the actual interval depends on oscillator tolerance.
     * Margin permits disarmed flash erase/save. ESC signal-loss timeout must
     * stop motors sooner; this watchdog is the CPU-hang/reset backstop. */
    RCC_LSICmd(ENABLE);
    uint32_t guard = 1000000;
    while (RCC_GetFlagStatus(RCC_FLAG_LSIRDY) == RESET && --guard) { }
    if (!guard) { return; }
    IWDG->KR = 0x5555; /* enable writes */
    IWDG->PR = 6;      /* /256 */
    IWDG->RLR = 1023;
    guard = 1000000;
    while (IWDG->SR && --guard) { }
    if (!guard) { return; }
    watchdogLastKickMs = millis();
    IWDG->KR = 0xAAAA; /* reload */
    IWDG->KR = 0xCCCC; /* start */
    watchdogStarted = true;
}

void largerdroneWatchdogPoll(void)
{
    /* Require scheduler return AND advancing system time. A frozen tick
     * cannot keep the independent watchdog alive by spinning this function. */
    const uint32_t now = millis();
    if (watchdogStarted && (uint32_t)(now - watchdogLastKickMs) >= 100) {
        IWDG->KR = 0xAAAA;
        watchdogLastKickMs = now;
    }
}

bool largerdroneWatchdogHealthy(void) { return watchdogStarted; }
