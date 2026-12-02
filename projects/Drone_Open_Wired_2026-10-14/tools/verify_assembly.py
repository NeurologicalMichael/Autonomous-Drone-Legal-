"""Independent nominal B-rep interference and interface checks; not physical qualification."""
from pathlib import Path
import json,math,itertools,time
from cad_core import *
ROOT=Path(__file__).absolute().parents[1]

def aabb(a,b,eps=.001):
 return all(min(a[i+3],b[i+3])-max(a[i],b[i])>eps for i in range(3))

def main():
 data=json.loads((ROOT/'cad/assembly_components.json').read_text());rs=data['components'];ss={}
 for r in rs:
  if r['collision_check']:ss[r['id']]=readstep(ROOT/r['step'])
 print('Loaded',len(ss),'solids/groups',flush=True)
 collisions=[];tested=0
 for a,b in itertools.combinations([r for r in rs if r['id'] in ss],2):
  if not aabb(a['bbox_mm'],b['bbox_mm']):continue
  tested+=1;v=overlap(ss[a['id']],ss[b['id']])
  if v>.008:collisions.append({'a':a['id'],'b':b['id'],'volume_mm3':v});print('OVERLAP',collisions[-1],flush=True)
 # Swept prop disks are intentionally conservative and are tested against all
 # airframe, housing, electronics, and routes, except each motor's own assembly.
 centers=json.loads((ROOT/'baseline/mechanical/Locked_Interfaces.json').read_text())['motor_centers_assembly_xy']
 prop=[]
 for pos,(x,y) in centers.items():
  disk=cylinder(x,y,14.5,53,8)
  for r in rs:
   if r['kind'] in ['motor','propeller','fastener'] or r['id'].startswith('Motor_Riser'):continue
   if not aabb([x-53,y-53,14.5,x+53,y+53,22.5],r['bbox_mm']):continue
   s=ss.get(r['id'])
   if s is None:s=readstep(ROOT/r['step'])
   v=overlap(disk,s)
   if v>.008:prop.append({'motor':pos,'component':r['id'],'volume_mm3':v})
 # Service plug is an allocation, not a claim about an unspecified cable.
 plug=box(-4.36,100.5,34,13,9,14);service=[]
 for identifier in ['Electronics_Carrier','Camera_Rigid_Cradle','Camera_Edge_Retainer','Vented_Removable_Canopy']:
  v=overlap(plug,ss[identifier]);service.append({'component':identifier,'allocated_USB_plug_overlap_mm3':v})
 # Camera field of view checked against a conservative +/-45 degree cone in XY.
 origin=(-.6386,116.71,16.85);angles=[]
 for pos,(x,y) in centers.items():
  d=math.hypot(x-origin[0],y-origin[1]);angle=math.degrees(math.atan2(abs(x-origin[0]),y-origin[1]))
  edge=angle-math.degrees(math.asin(53/d));angles.append({'motor':pos,'nearest_disk_horizontal_angle_deg':edge,'outside_45_deg_half_angle':edge>45})
 out={'scope':'Nominal CAD only; manufacturer legacy camera and allocated BEC/battery envelopes require receiving checks.',
      'aabb_filtered_exact_boolean_pairs':tested,'unclassified_positive_volume_interferences':collisions,
      'prop_radius_mm':53,'prop_swept_z_mm':[14.5,22.5],'prop_interferences':prop,
      'allocated_camera_USB_service_check':service,'camera_conservative_FOV_check':angles,
      'no_hardware_model_fit_scaling':all(not r['fit_scaling_applied'] for r in rs)}
 (ROOT/'verification/assembly_fit_audit.json').write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps(out,indent=2),flush=True)
if __name__=='__main__':main()
