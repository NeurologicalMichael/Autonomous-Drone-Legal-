from pathlib import Path
import json,shutil
from cad_core import *
ROOT=Path(__file__).absolute().parents[1]
history=ROOT/'history/guarded_checkpoint';history.mkdir(parents=True,exist_ok=True)
for relative in ['cad/Drone_Assembly_Casing_Engineering.step','presentation/Drone_Assembly_REVIEW.blend','presentation/assembly_review_isometric.png','REVIEW_CHECKPOINT.txt','print/NEW_PRINT_Vented_Removable_Canopy.stl','cad/Vented_Removable_Canopy.step']:
 p=ROOT/relative
 if p.exists():shutil.move(str(p),history/p.name)
data=json.loads((ROOT/'cad/assembly_components.json').read_text())
data['components']=[r for r in data['components'] if r['id'] not in ['Vented_Removable_Canopy','Canopy_Fasteners']]
for r in data['components']:
 if r['id'] in ['Receiver','Receiver_Headers'] and not r.get('shifted_for_retention'):
  s=move(readstep(ROOT/r['step']),x=-8);step(s,ROOT/r['step']);mesh(s,.05).export(ROOT/r['mesh'])
  p=properties(s);r['volume_mm3']=p['volume_mm3'];r['bbox_mm']=p['bbox_mm'];r['shifted_for_retention']=True
 if r['id'] in ['Camera_BEC','Camera_BEC_Inductor'] and not r.get('shifted_for_straps'):
  s=move(readstep(ROOT/r['step']),x=14);step(s,ROOT/r['step']);mesh(s,.05).export(ROOT/r['mesh'])
  p=properties(s);r['volume_mm3']=p['volume_mm3'];r['bbox_mm']=p['bbox_mm'];r['shifted_for_straps']=True
 if r['id'] in ['Electronics_Carrier','Camera_Rigid_Cradle','Camera_Edge_Retainer']:
  s=readstep(ROOT/'cad'/(r['id']+'.step'));step(s,ROOT/r['step']);mesh(s,.05).export(ROOT/r['mesh'])
  p=properties(s);r['volume_mm3']=p['volume_mm3'];r['bbox_mm']=p['bbox_mm']
  if r['id']=='Electronics_Carrier':r['label']='Open electronics carrier';r['status']='NEW_PRINT_OPEN_REVISION';r['assumptions']='Upper guard and all four guard attachment ears removed at user request. Frame and PCB interfaces preserved.'
data['revision']='OPEN WIRED 2026-10-14';data['upper_guard']='REMOVED at user request; exposed electronics stack'
(ROOT/'cad/assembly_components.json').write_text(json.dumps(data,indent=2)+'\n')
print('Open revision prepared:',len(data['components']),'components')
