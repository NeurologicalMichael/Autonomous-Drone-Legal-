"""Name and round-trip the isolated STEP master; never connects to Fusion."""
from pathlib import Path
import json, math
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

ROOT=Path(__file__).resolve().parent; OUT=ROOT/'revised'
p=OUT/'Drone_Modular_175x_Printable_Joints_MASTER.step'
names={'1':'Drone_Modular_175x_Printable_Joints_MASTER','1.1':'Center_Body','1.2':'Front_Right_Arm','1.3':'Front_Left_Arm','1.4':'Rear_Left_Arm','1.5':'Rear_Right_Arm'}
data=p.read_text()
for suffix,name in sorted(names.items(),key=lambda x:len(x[0]),reverse=True):
 data=data.replace("'Open CASCADE STEP translator 7.7 "+suffix+"'", "'"+name+"'")
p.write_text(data)
r=STEPControl_Reader(); assert r.ReadFile(str(p))==IFSelect_RetDone
r.TransferRoots(); shape=r.OneShape(); explorer=TopExp_Explorer(shape,TopAbs_SOLID); solids=[]
while explorer.More(): solids.append(explorer.Current()); explorer.Next()
assert len(solids)==5
rows=[]
for i,s in enumerate(solids):
 assert BRepCheck_Analyzer(s).IsValid()
 props=GProp_GProps(); BRepGProp.VolumeProperties_s(s,props)
 c=props.CentreOfMass(); b=Bnd_Box(); BRepBndLib.AddOptimal_s(s,b,False,False)
 bounds=b.Get()
 rows.append({'part':names['1.'+str(i+1)],'volume_mm3':props.Mass(),'centroid_mm':[c.X(),c.Y(),c.Z()],'bounds_mm':bounds})
record=json.loads((OUT/'CAD_Verification.json').read_text())
volume_error=abs(rows[0]['volume_mm3']-record['revised_center_volume_mm3'])
# STEP spline serialization and surface integration have finite precision.
# 0.1 mm3 is 0.00015% of this body; also check tight dimensional bounds below.
assert volume_error<.1, {'exported':rows[0], 'expected_mm3':record['revised_center_volume_mm3'], 'all_rows':rows}
assert all(all(math.isfinite(v) for v in x['centroid_mm']) for x in rows)
frame=Bnd_Box(); BRepBndLib.AddOptimal_s(shape,frame,False,False); bounds=frame.Get()
dimensions=[bounds[a+3]-bounds[a] for a in range(3)]
assert abs(dimensions[0]-375.9834)<.001 and abs(dimensions[1]-383.1395)<.001 and abs(dimensions[2]-9)<.001
result={'STEP_round_trip_pass':True,'named_products':list(names.values()),'parts':rows,'assembled_dimensions_mm':dimensions,'all_5_BReps_valid':True,'center_volume_round_trip_difference_mm3':volume_error,'center_volume_round_trip_tolerance_mm3':.1,'assembled_dimension_check_tolerance_mm':.001}
(OUT/'STEP_Export_Verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'round_trip':True,'part_count':len(solids),'assembled_dimensions_mm':dimensions}))
