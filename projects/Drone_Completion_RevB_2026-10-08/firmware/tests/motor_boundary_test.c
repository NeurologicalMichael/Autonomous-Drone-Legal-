#include <assert.h>
#include <stdio.h>
#include "../inav/src/main/drivers/largerdrone_motor_codec.h"
int main(void) {
    for (int i=0;i<=1000;i++) {
        float u=i/1000.0f;
        assert(largerdroneMotorEncode(u,false,true)==0);
        assert(largerdroneMotorEncode(u,false,false)==1000);
        uint16_t d=largerdroneMotorEncode(u,true,true);
        assert(d>=48 && d<=2047); /* No reserved DShot commands 1..47. */
        if(i) assert(d>=largerdroneMotorEncode((i-1)/1000.0f,true,true));
    }
    assert(largerdroneMotorEncode(NAN,true,true)==0);
    assert(largerdroneMotorEncode(INFINITY,true,false)==0);
    assert(largerdroneMotorEncode(-0.01f,true,true)==0);
    assert(largerdroneMotorEncode(1.01f,true,false)==0);
    assert(largerdroneMotorEncode(0,true,false)==1000);
    assert(largerdroneMotorEncode(1,true,false)==2000);
    assert(largerdroneMotorEncode(0,true,true)==48);
    assert(largerdroneMotorEncode(1,true,true)==2047);
    puts("PASS: 1001-point monotonicity/disarmed sweep, reserved-command exclusion, invalid-input rejection and endpoints.");
}
