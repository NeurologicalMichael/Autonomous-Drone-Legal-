/* GPL-3.0-or-later. Portable one-direction ESC command boundary. */
#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <math.h>
static inline uint16_t largerdroneMotorEncode(float command, bool armed, bool digital)
{
    /* Invalid commands stop output; they are never promoted to full throttle. */
    if (!isfinite(command) || command < 0.0f || command > 1.0f) {
        return 0;
    }
    if (!armed) {
        return digital ? 0 : 1000;
    }
    return digital ? (uint16_t)(48.0f + command * 1999.0f)
                   : (uint16_t)(1000.0f + command * 1000.0f);
}
