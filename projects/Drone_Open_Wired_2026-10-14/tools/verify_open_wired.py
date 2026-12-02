from pathlib import Path
import json,hashlib,itertools,math,numpy as np,trimesh
from cad_core import *
from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere
ROOT=Path(__file__).absolute().parents[1]
data=json.loads((ROOT/'cad/assembly_components.json').read_text());rs=data['components'];by={r['id']:r for r in rs};ss={}
def get(r):
 if r['id'] not in ss:ss[r['id']]=readstep(ROOT/r['step'])
 return ss[r['id']]
def aabb(a,b):return all(min(a[i+3],b[i+3])-max(a[i],b[i])>.001 for i in range(3))
routes=json.loads((ROOT/'docs/wire_routes.json').read_text())['routes'];route={r['id']:r for r in routes}
targets=[r for r in rs if r['kind'] in ['frame','printed','electronics','casing'] and r['id']!='ESC_Capacitor']
wire_hits=[];intended=[];pairs=0
for w in [r for r in rs if r['kind']=='wire']:
 shape=None
 for r in targets:
  if not aabb(w['bbox_mm'],r['bbox_mm']):continue
  pairs+=1
  if shape is None:
   shape=get(w)
   # Ignore an explicit 4mm endpoint region at both ends. Commercial endpoint
   # geometry is allocated; internal route penetration still must be fixed.
   for end in [route[w['id']]['points_mm'][0],route[w['id']]['points_mm'][-1]]:
    shape=cut(shape,BRepPrimAPI_MakeSphere(gp_Pnt(*end),4).Shape())
  v=overlap(shape,get(r))
  if v>.015:
   hit={'wire':w['id'],'component':r['id'],'volume_mm3':v}
   if w['id']=='Camera_5V_5V' and r['id']=='Camera_SS14':hit['reason']='Intentional positive-feed connection inside insulated diode allocation';intended.append(hit)
   else:wire_hits.append(hit);print('WIRE HIT',hit,flush=True)
prop_hits=[];centers=json.loads((ROOT/'baseline/mechanical/Locked_Interfaces.json').read_text())['motor_centers_assembly_xy']
for pos,(x,y) in centers.items():
 disk=cylinder(x,y,14.5,53,8);bb=[x-53,y-53,14.5,x+53,y+53,22.5]
 for r in rs:
  if r['kind'] in ['motor','propeller','fastener'] or r['id'].startswith('Motor_Riser'):continue
  if aabb(bb,r['bbox_mm']):
   v=overlap(disk,get(r))
   if v>.01:prop_hits.append({'motor':pos,'component':r['id'],'volume_mm3':v})
retention_hits=[]
for a in [r for r in rs if r['kind']=='retention']:
 for b in [r for r in rs if r['kind'] in ['printed','frame']]:
  if not aabb(a['bbox_mm'],b['bbox_mm']):continue
  v=overlap(get(a),get(b))
  if v>.015:retention_hits.append({'retention':a['id'],'part':b['id'],'volume_mm3':v})
mesh_reports=[]
for path in sorted((ROOT/'print').glob('*.stl')):
 m=trimesh.load_mesh(path,process=True);components=m.split(only_watertight=False)
 mesh_reports.append({'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'units':'mm','dimensions_mm':m.extents.tolist(),'minimum_z_mm':float(m.bounds[0,2]),'watertight':bool(m.is_watertight),'consistent_winding':bool(m.is_winding_consistent),'connected_components':len(components),'volume_mm3':float(m.volume)})
preservation=[]
for name in ['Center_Body_175x_Print_Fix.stl','Front_Left_Arm_175x_Clean.stl','Front_Right_Arm_175x_Clean.stl','Rear_Left_Arm_175x_Clean.stl','Rear_Right_Arm_175x_Clean.stl','ESC_20mm_Adapter_35x38.stl']:
 a=ROOT/'baseline/mechanical'/name;b=ROOT/'print'/('KEEP_EXISTING_'+name)
 preservation.append({'file':name,'byte_identical':a.read_bytes()==b.read_bytes()})
out={'scope':'Nominal CAD checks only; wire endpoint regions intentionally excluded within 4mm. Wire-to-wire contact and flexible tightening remain illustrative.',
 'guard_absent':not any(r['id']=='Vented_Removable_Canopy' for r in rs),
 'wire_count':len(routes),'exact_wire_solid_pairs':pairs,'wire_internal_interferences':wire_hits,'intentional_connections':intended,'prop_swept_disk_interferences':prop_hits,'retention_print_interferences':retention_hits,
 'minimum_centerline_bend_radius_mm':min(r['minimum_bend_radius_mm'] for r in routes),'mesh_checks':mesh_reports,'preserved_parts':preservation,
 'all_STLs_watertight_single_component':all(r['watertight'] and r['consistent_winding'] and r['connected_components']==1 for r in mesh_reports)}
(ROOT/'verification/open_wired_audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ['mesh_checks','preserved_parts']},indent=2),flush=True)
