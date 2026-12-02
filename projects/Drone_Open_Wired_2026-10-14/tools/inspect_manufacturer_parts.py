from pathlib import Path
import json,requests
from cad_core import *
ROOT=Path(__file__).absolute().parents[1]
records=[]
for r in json.loads((ROOT/'verification/model_geometry_audit.json').read_text()):
 records.append({'file':r['file'],'bbox':r['assembly']['bbox_mm'],'big_solids':sorted(r['solids'],key=lambda v:v['volume_mm3'],reverse=True)[:8]})
(ROOT/'verification/large_manufacturer_solids.json').write_text(json.dumps(records,indent=2)+'\n')
p=json.loads((ROOT/'models/RUSH_BEC_listing.json').read_text())['product'];url=p['images'][0]['src']
r=requests.get(url,timeout=25);r.raise_for_status();(ROOT/'models/RUSH_BEC_main.jpg').write_bytes(r.content)
s=readstep(ROOT/'baseline/mechanical/Drone_Modular_175x_Printable_Joints_MASTER.step')
for i,part in enumerate(solids(s)):mesh(part).export(ROOT/'verification'/('baseline_frame_'+str(i)+'.stl'))
print(json.dumps(records[:1],indent=2),flush=True)
