/* GPL-3.0-or-later. Board-specific independent watchdog interface. */
#pragma once
#include <stdbool.h>
void largerdroneWatchdogStart(void);
void largerdroneWatchdogPoll(void);
bool largerdroneWatchdogHealthy(void);
