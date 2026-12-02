from pathlib import Path
import struct,math,json
from OCP.STEPControl import STEPControl_Reader
from OCP.gp import gp_Pnt
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'revised'
r=STEPControl_Reader();r.ReadFile(str(OUT/'Center_Body_175x_Print_Fix.step'));r.TransferRoots();shape=r.OneShape()
layer=BRepAlgoAPI_Common(shape,BRepPrimAPI_MakeBox(gp_Pnt(-60,-105,.1999),120,210,.0001).Shape()).Shape()
data=(OUT/'Center_Body_Assembly_Coordinates.stl').read_bytes();n=struct.unpack_from('<I',data,80)[0];points=set()
for i in range(n):
 t=struct.unpack_from('<12fH',data,84+50*i);vs=[tuple(t[k:k+3]) for k in [3,6,9]]
 if t[2]>.999 and all(abs(v[2])<1e-5 for v in vs):points.update(vs)
results=[]
for point in points:
 vertex=BRepBuilderAPI_MakeVertex(gp_Pnt(*point)).Vertex();dist=BRepExtrema_DistShapeShape(vertex,layer);dist.Perform();assert dist.IsDone()
 d=dist.Value();results.append({'point_mm':point,'distance_to_previous_layer_mm':d,'lateral_unsupported_distance_mm':math.sqrt(max(0,d*d-.1999**2))})
results.sort(key=lambda x:x['lateral_unsupported_distance_mm'],reverse=True)
record={'sampled_ledge_vertices':len(points),'previous_layer_native_z_mm':.2,'max_unsupported_lateral_distance_mm':results[0]['lateral_unsupported_distance_mm'] if results else 0,'worst_samples':results[:8]}
(OUT/'Remaining_Ledge_Check.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
