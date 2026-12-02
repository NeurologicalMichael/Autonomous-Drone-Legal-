"""Exercise real INAV MSP parser, mission storage, and disarmed startup."""
import subprocess,socket,time,struct,json,tempfile,os,functools,operator
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def xor(x):return functools.reduce(operator.xor,x,0)
def msp(s,cmd,data=b''):
    raw=bytes([len(data),cmd])+data;s.sendall(b'$M<'+raw+bytes([xor(raw)]))
    def exact(n):
        result=b''
        while len(result)<n:
            chunk=s.recv(n-len(result))
            if not chunk:raise RuntimeError('SITL disconnected')
            result+=chunk
        return result
    assert exact(2)==b'$M';kind=exact(1);size,reply=exact(2);payload=exact(size);check=exact(1)[0]
    assert reply==cmd and check==xor(bytes([size,reply])+payload)
    return kind,payload
def main():
    log=open(ROOT/'verification/sitl_runtime.log','w')
    proc=subprocess.Popen([str(ROOT/'firmware/build-sitl/bin/SITL.elf'),'--path',str(ROOT/'verification/sitl_test_eeprom.bin')],stdout=log,stderr=subprocess.STDOUT)
    tests=[]
    try:
        for i in range(100):
            try:s=socket.create_connection(('127.0.0.1',5760),timeout=.3);break
            except OSError:time.sleep(.1)
        else:raise RuntimeError('SITL did not open MSP port')
        s.settimeout(3);time.sleep(3)
        kind,version=msp(s,1);assert kind==b'>' and len(version)>=3;tests.append('MSP API handshake')
        _,motors=msp(s,104);values=struct.unpack('<8H',motors);assert all(v==0 for v in values);tests.append('boot stays disarmed with zero motor commands')
        kind,_=msp(s,209,b'\x01');assert kind==b'!';tests.append('malformed mission rejected')
        # Fictional coordinates for protocol testing only, never a flight mission.
        wp=struct.pack('<BBiiiHHHB',1,1,10000000,20000000,500,100,0,0,0xa5)
        kind,_=msp(s,209,wp);assert kind==b'>';_,read=msp(s,118,b'\x01');assert read==wp;tests.append('waypoint coordinates/altitude/flags round-trip')
        _,info=msp(s,20);assert info[2:4]==b'\x01\x01';tests.append('mission validity and waypoint count')
        kind,_=msp(s,19,b'\x00');assert kind==b'>';tests.append('mission saved to nonvolatile simulated EEPROM')
        # Invalid packets must not alter the accepted mission or start outputs.
        s.sendall(b'$M<\x01\xd1\x02\x00');time.sleep(.1)
        _,read=msp(s,118,b'\x01');assert read==wp;tests.append('bad-checksum packet has no side effect')
        _,gps=msp(s,106);assert gps[0]==0;tests.append('missing GPS reports no fix')
        _,motors=msp(s,104);assert all(v==0 for v in struct.unpack('<8H',motors));tests.append('mission upload never automatically arms')
        # Overwrite RAM, then restore the previously saved mission.
        changed=struct.pack('<BBiiiHHHB',1,1,11000000,22000000,600,100,0,0,0xa5)
        msp(s,209,changed);msp(s,18,b'\x00');_,read=msp(s,118,b'\x01');assert read==wp;tests.append('saved mission reload restores coordinates after RAM changes')
        s.close()
    finally:
        proc.terminate()
        try:proc.wait(timeout=3)
        except subprocess.TimeoutExpired:proc.kill();proc.wait()
        log.close()
    report={'result':'PASS','tests':tests,'scope':'Real INAV SITL command/mission startup tests. No simulated airframe motion, closed-loop flight, physical sensors, or flight readiness established.'}
    (ROOT/'verification/sitl_tests.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
