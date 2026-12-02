"""Save the corrected review checkpoint. This is not a manufacturing release."""
from pathlib import Path
import json,zipfile,shutil
from cad_core import *
ROOT=Path(__file__).absolute().parents[1]
data=json.loads((ROOT/'cad/assembly_components.json').read_text())
retainer=readstep(ROOT/'cad/Camera_Edge_Retainer.step')
mesh(retainer,.065).export(ROOT/'models/assembly_meshes/Camera_Edge_Retainer.stl')
step(retainer,ROOT/'cad/components/Camera_Edge_Retainer.step')
for r in data['components']:
 if r['id']=='Camera_Edge_Retainer':
  r['bbox_mm']=properties(retainer)['bbox_mm'];r['volume_mm3']=properties(retainer)['volume_mm3']
(ROOT/'cad/assembly_components.json').write_text(json.dumps(data,indent=2)+'\n')
shapes=[readstep(ROOT/r['step']) for r in data['components']]
step(compound(shapes),ROOT/'cad/Drone_Assembly_Casing_Engineering.step')
v=overlap(retainer,readstep(ROOT/'cad/Camera_Rigid_Cradle.step'))
assert v<.001,v
(ROOT/'verification/review_checkpoint.json').write_text(json.dumps({'camera_retainer_cradle_overlap_mm3':v,'components':len(shapes),'release_status':'WORK IN PROGRESS / REVIEW ONLY'},indent=2)+'\n')
(ROOT/'REVIEW_CHECKPOINT.txt').write_text('DRONE ASSEMBLY / CASING - REVIEW CHECKPOINT 2026-10-14\n\nOpen cad/Drone_Assembly_Casing_Engineering.step in Fusion or another STEP-capable CAD application. Units: millimeters. The preview image is an illustration of this CAD checkpoint.\n\nSTATUS: WORK IN PROGRESS. This is not the completed manufacturing or flight-ready package. Final Fusion history/export, comprehensive fastener/routing verification, Blender presentation and interactive viewer are unfinished. No purchases made.\n\nThe selected frame and all motor centers are preserved. New STLs are preliminary; do not print until the final audit. Manufacturer camera CAD depicts an older module revision; the camera BEC is an allocated envelope, not a verified manufacturer model. Battery and ESC revisions, fastener depth, incoming camera, cooling, print fit and all physical testing require verification.\n\nThe small camera cradle/retainer interference identified in the first audit has been corrected (zero B-rep overlap in this checkpoint). Other audit reports describe their individual scope and do not establish complete physical fit.\n')
print('Corrected STEP review checkpoint saved.',flush=True)
