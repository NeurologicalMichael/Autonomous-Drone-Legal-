/* Host-only register mock; never used by the ARM build. */
#pragma once
#include <stdint.h>
#include <stdbool.h>
typedef struct { volatile uint32_t KR,PR,RLR,SR; } mockIwdg_t;
extern mockIwdg_t mockIwdg;
#define IWDG (&mockIwdg)
#define ENABLE 1
#define RESET 0
#define RCC_FLAG_LSIRDY 1
void RCC_LSICmd(int enable);
int RCC_GetFlagStatus(int flag);
