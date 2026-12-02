"""Exercise configuration syntax against the compiled INAV 9.1 SITL CLI."""
import socket,subprocess,time,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 log=open(ROOT/'verification/cli_sitl_runtime.log','w');proc=subprocess.Popen([str(ROOT/'firmware/build-sitl/bin/SITL.elf'),'--path',str(ROOT/'verification/cli_test_eeprom.bin')],stdout=log,stderr=subprocess.STDOUT)
 results=[]
 try:
  for _ in range(100):
   try:s=socket.create_connection(('127.0.0.1',5760),timeout=.2);break
   except OSError:time.sleep(.1)
  else:raise RuntimeError('SITL unavailable')
  s.settimeout(.1);time.sleep(2)
  def read_prompt():
   data=b'';end=time.monotonic()+4
   while time.monotonic()<end:
    try:data+=s.recv(65536)
    except socket.timeout:continue
    if data.endswith(b'# '):return data.decode(errors='replace')
   raise RuntimeError('CLI prompt timeout: '+repr(data[-200:]))
  s.sendall(b'#');read_prompt()
  for filename in ['bench_and_manual.cli','waypoint_stage_ONLY_AFTER_MANUAL_FLIGHT.cli']:
   for line in (ROOT/'firmware/config'/filename).read_text().splitlines():
    if not line or line.startswith('#') or line=='save':continue
    s.sendall(line.encode()+b'\n');reply=read_prompt();ok=not any(x in reply.lower() for x in ['invalid','unknown','parse error','out of range'])
    results.append({'command':line,'accepted':ok,'response':reply})
    assert ok,(line,reply)
  s.close()
 finally:
  proc.terminate()
  try:proc.wait(timeout=3)
  except subprocess.TimeoutExpired:proc.kill();proc.wait()
  log.close()
 (ROOT/'verification/cli_profile_tests.json').write_text(json.dumps({'result':'PASS','commands':results,'scope':'Syntax accepted by real INAV 9.1 SITL. No physical sensor orientation, control gains, ESC waveforms or flight behavior established.'},indent=2)+'\n');print('PASS:',len(results),'CLI commands')
if __name__=='__main__':main()
