from pathlib import Path
import json,math
from cad_core import *
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
ROOT=Path(__file__).absolute().parents[1]
frame=readstep(ROOT/'baseline/mechanical/Drone_Modular_175x_Printable_Joints_MASTER.step')
centers=json.loads((ROOT/'baseline/mechanical/Locked_Interfaces.json').read_text())['motor_centers_assembly_xy']
records=[];e=TopExp_Explorer(frame,TopAbs_FACE)
while e.More():
 face=TopoDS.Face_s(e.Current());surface=BRepAdaptor_Surface(face)
 if surface.GetType()==GeomAbs_Cylinder:
  c=surface.Cylinder();p=c.Location();axis=c.Axis().Direction()
  if abs(axis.Z())>.9999:
   for name,xy in centers.items():
    distance=math.hypot(p.X()-xy[0],p.Y()-xy[1])
    if distance<6:records.append({'motor':name,'center_offset_mm':[p.X()-xy[0],p.Y()-xy[1]],'diameter_mm':2*c.Radius(),'face_bbox_mm':properties(face)['bbox_mm']})
 e.Next()
pilot_checks=[]
for name,(x,y) in centers.items():
 pilot=cylinder(x,y,-1.2,2.5,1.2)
 pilot_checks.append({'motor':name,'pad_top_z_mm':0,'manufacturer_rear_pilot_mm':[5,1.2],
  'pilot_interference_without_riser_mm3':overlap(frame,pilot),
  'pilot_interference_with_3mm_riser_mm3':overlap(frame,move(pilot,z=3))})
(ROOT/'verification/motor_interface_audit.json').write_text(json.dumps({'cylinders':records,'rear_pilot_checks':pilot_checks,'source_motor_dimension_drawing':'models/Happymodel_EX1404.jpg','mount_pattern':'Manufacturer drawing 4 x M2 on diameter 9 +/- 0.05 mm; frame opposing pitch 9 mm','assumptions':'Thread insertion and delivered motor revision require receiving check'},indent=2)+'\n')
print(json.dumps(pilot_checks,indent=2),flush=True)
print(json.dumps(records[:9],indent=2),flush=True)
