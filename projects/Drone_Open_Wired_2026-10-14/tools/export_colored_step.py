"""Named colored STEP assembly and per-solid display meshes; never scale to fit."""
from pathlib import Path
import json
from cad_core import *
from color_palette import color_for
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ColorType
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.TDataStd import TDataStd_Name
from OCP.Quantity import Quantity_Color,Quantity_TOC_RGB
ROOT=Path(__file__).absolute().parents[1]
data=json.loads((ROOT/'cad/assembly_components.json').read_text())
doc=TDocStd_Document(TCollection_ExtendedString('Drone Open Wired'))
st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main());ct=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
parent=st.NewShape();TDataStd_Name.Set_s(parent,TCollection_ExtendedString('Drone Open Wired 2026-10-14'))
display=[]
(ROOT/'models/display_meshes').mkdir(exist_ok=True)
for r in data['components']:
 shape=readstep(ROOT/r['step']);col=color_for(r)
 # A presentation split preserves exact existing solids while making chips,
 # solder, ceramic and plated parts visibly different from their PCB substrate.
 for i,s in enumerate(solids(shape)):
  p=properties(s);b=p['bbox_mm'];rgb=col;name=r['id']+'__'+str(i)
  dx,dy,dz=[b[k+3]-b[k] for k in range(3)]
  if r['id']=='Flight_Controller':
   if dx>40 and dy>40 and dz<2:rgb=(.08,.34,.17)
   elif dz<.75 and max(dx,dy)<2.2:rgb=(.64,.48,.29) # ceramic chip body / terminations are approximated by solid size
   elif max(dx,dy)>9 and dz<3:rgb=(.055,.055,.06)
   elif dz>3 and p['volume_mm3']>20:rgb=(.87,.86,.81)
   else:rgb=(.38,.39,.40) if p['volume_mm3']<1 else (.055,.055,.06)
  if r['id']=='Flight_5V_Buck':
   if dx>9 and dy>12 and dz<1.5:rgb=(.08,.34,.17)
   elif dz>1 and max(dx,dy)>3:rgb=(.10,.10,.105)
   else:rgb=(.68,.70,.72)
  if r['id']=='Camera_Compute':
   if abs(dy-1.25)<.03 and (dx>10 and dz>10):rgb=(.08,.34,.17)
   elif b[1]>110 and 7<dx<9 and 7<dz<9:rgb=(.035,.055,.075)
   elif p['volume_mm3']>200 and dy>4:rgb=(.035,.035,.04)
   elif p['volume_mm3']<3:rgb=(.68,.70,.72)
   elif b[2]>28:rgb=(.68,.70,.72)
   else:rgb=(.08,.09,.10)
  label=st.AddShape(s,False);TDataStd_Name.Set_s(label,TCollection_ExtendedString(name))
  ct.SetColor(label,Quantity_Color(*rgb,Quantity_TOC_RGB),XCAFDoc_ColorType.XCAFDoc_ColorSurf)
  instance=st.AddComponent(parent,label,TopLoc_Location());TDataStd_Name.Set_s(instance,TCollection_ExtendedString(name))
  # Split only the three exact vendor/board groups; all other meshes already
  # correspond to intentional material groups and remain a single export.
  if r['id'] in ['Flight_Controller','Flight_5V_Buck','Camera_Compute']:
   path='models/display_meshes/'+name+'.stl';mesh(s,.055).export(ROOT/path)
   display.append({'name':name,'parent':r['id'],'mesh':path,'srgb':rgb})
 r['srgb']=col
st.UpdateAssemblies()
w=STEPCAFControl_Writer();w.SetColorMode(True);w.SetNameMode(True);assert w.Transfer(doc)
out=ROOT/'cad/Drone_Open_Wired_Colored.step';assert w.Write(str(out)).name=='IFSelect_RetDone'
(ROOT/'cad/display_parts.json').write_text(json.dumps(display,indent=2)+'\n')
(ROOT/'cad/assembly_components.json').write_text(json.dumps(data,indent=2)+'\n')
print('Colored named STEP saved; display subsolids:',len(display),flush=True)
