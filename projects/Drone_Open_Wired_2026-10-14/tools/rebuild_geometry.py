from pathlib import Path
import subprocess,sys,json
ROOT=Path(__file__).absolute().parents[1]
commands=['generate_printed_parts.py','prepare_open_revision.py','build_wiring.py','verify_open_wired.py','export_colored_step.py']
for name in commands:
 print('START',name,flush=True)
 with (ROOT/'verification'/(name[:-3]+'.log')).open('w') as f:
  subprocess.run([sys.executable,str(ROOT/'tools'/name)],stdout=f,stderr=subprocess.STDOUT,check=True)
 print('DONE',name,flush=True)
audit=json.loads((ROOT/'verification/open_wired_audit.json').read_text())
assert not audit['wire_internal_interferences'],audit['wire_internal_interferences']
assert not audit['retention_print_interferences'],audit['retention_print_interferences']
assert not audit['prop_swept_disk_interferences'],audit['prop_swept_disk_interferences']
print('GEOMETRY CHECKS PASS',flush=True)
