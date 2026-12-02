/* GPL-3.0-or-later. Executes actual target watchdog code against host registers.
 * It tests register/clock behavior, not physical LSI timing or MCU reset. */
#include <assert.h>
#include <stdio.h>
#include <platform.h>
mockIwdg_t mockIwdg;
static uint32_t testNow;
static int lsiReady;
uint32_t millis(void) { return testNow; }
void RCC_LSICmd(int enable) { assert(enable==ENABLE); }
int RCC_GetFlagStatus(int flag) { assert(flag==RCC_FLAG_LSIRDY); return lsiReady; }
#include "../inav/src/main/target/LARGERDRONEF405/target.c"
int main(void)
{
    assert(!largerdroneWatchdogHealthy());
    largerdroneWatchdogStart(); /* LSI never ready: bounded failure */
    assert(!largerdroneWatchdogHealthy());
    lsiReady=1;mockIwdg.SR=1;
    largerdroneWatchdogStart(); /* registers never ready: bounded failure */
    assert(!largerdroneWatchdogHealthy());
    mockIwdg.SR=0;largerdroneWatchdogStart();
    assert(largerdroneWatchdogHealthy());
    assert(mockIwdg.PR==6 && mockIwdg.RLR==1023 && mockIwdg.KR==0xCCCC);
    mockIwdg.KR=0;testNow=99;largerdroneWatchdogPoll();assert(mockIwdg.KR==0);
    testNow=100;largerdroneWatchdogPoll();assert(mockIwdg.KR==0xAAAA);
    mockIwdg.KR=0;largerdroneWatchdogPoll();assert(mockIwdg.KR==0); /* frozen tick */
    testNow=199;largerdroneWatchdogPoll();assert(mockIwdg.KR==0);
    testNow=200;largerdroneWatchdogPoll();assert(mockIwdg.KR==0xAAAA);
    testNow=UINT32_MAX-10;largerdroneWatchdogPoll();mockIwdg.KR=0;
    testNow=50;largerdroneWatchdogPoll();assert(mockIwdg.KR==0); /* 61 ms over wrap */
    testNow=91;largerdroneWatchdogPoll();assert(mockIwdg.KR==0xAAAA);
    puts("PASS: actual watchdog target code, bounded startup failures, register configuration, cadence, frozen-tick refusal and unsigned time wrap.");
}
