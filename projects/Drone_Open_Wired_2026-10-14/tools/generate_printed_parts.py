"""Build auditable accessory solids; preserve all five authoritative frame parts.

The same primitive operation plan is replayed as scoped parametric Fusion features.
No operation targets a hardware or original frame body.
"""
from pathlib import Path
import json,math
from cad_core import *
ROOT=Path(__file__).absolute().parents[1]
PARAMS={
 'drn_carrier_t':2.,'drn_carrier_z':4.,'drn_cap_skin':1.2,'drn_cap_roof_z':48.,
 'drn_mount_span_x':35.,'drn_mount_span_y':38.,'drn_M2_clearance':2.2,
 'drn_motor_riser_t':3.,'drn_motor_riser_OD':20.,'drn_motor_pilot_clearance':5.6,
 'drn_motor_mount_pitch':9.,'drn_camera_board_width':17.8,'drn_camera_edge_clearance':.4,
 'drn_camera_foot_t':2.,'drn_lid_side_clearance':.4,'drn_vent_width':5.,
 'drn_receiver_clearance_width':28.,'drn_receiver_clearance_length':50.}

def value(item):
 if isinstance(item,(int,float)):return float(item)
 return float(eval(item,{'__builtins__':{}},PARAMS))

class Part:
 def __init__(self,name,label,description,print_flip=False):
  self.name=name;self.label=label;self.description=description;self.ops=[];self.shape=None;self.print_flip=print_flip
 def add(self,kind,origin,size,operation='join',axis='z',note=''):
  vals=list(map(value,origin));dims=list(map(value,size))
  tool=box(*vals,*dims) if kind=='box' else cylinder(*vals,dims[0]/2,dims[1],{'z':(0,0,1),'x':(1,0,0),'y':(0,1,0)}[axis])
  self.shape=tool if self.shape is None else (cut(self.shape,tool) if operation=='cut' else fuse(self.shape,tool))
  self.ops.append({'kind':kind,'origin':origin,'size':size,'operation':'new' if len(self.ops)==0 else operation,'axis':axis,'note':note})
  return self
 def b(self,x,y,z,w,d,h,op='join',note=''):return self.add('box',[x,y,z],[w,d,h],op,note=note)
 def c(self,x,y,z,diam,length,op='cut',axis='z',note=''):return self.add('cylinder',[x,y,z],[diam,length],op,axis,note)
 def save(self):
  assert properties(self.shape)['valid'],self.name
  assert len(solids(self.shape))==1,(self.name,'Disconnected solid',len(solids(self.shape)))
  step(self.shape,ROOT/'cad'/(self.name+'.step'))
  m=mesh(self.shape,.035)
  assert m.is_watertight and m.is_winding_consistent,(self.name,'Invalid mesh')
  if self.print_flip:m.apply_transform(trimesh.transformations.rotation_matrix(math.pi,[1,0,0]))
  m.apply_translation(-m.bounds[0]);m.export(ROOT/'print'/(self.label+'_'+self.name+'.stl'))
  return {'id':self.name,'label':self.label,'description':self.description,'operations':self.ops,
     'assembly':properties(self.shape),'print_bbox_mm':m.extents.tolist(),'print_flip_X_180':self.print_flip,
     'STL_units':'mm','watertight':bool(m.is_watertight),'connected_solids':1,
     'solid_mass_g_PETG_1p27':properties(self.shape)['volume_mm3']*.00127}

def carrier():
 p=Part('Electronics_Carrier','NEW_PRINT','Light lattice carrier, peripheral shelves, battery rails and vented GPS saddle; original frame untouched.')
 z='drn_carrier_z';t='drn_carrier_t'
 p.b(-23,-25,z,46,50,t)
 p.b(-19,-21,3,38,42,4,'cut','Open central relief; frame/PCB are never targets.')
 for x in [-17.5,17.5]:
  for y in [-19,19]:p.c(x,y,z,8,t,'join',note='Mounting bosses preserve full 35 x 38 mm pattern.')
 for y in [-30,26]:p.b(-57,y,z,114,4,t)
 for x in [-20,16]:
  for y in [-29,19]:p.b(x,y,z,4,10,t)
 p.b(-65,-27,z,32,54,t);p.b(-62,-24,3,26,48,4,'cut')
 # Receiver straps pass dedicated plastic slots outside the original frame.
 for y in [-16,16]:
  p.b(-37,y-3,z,5.5,6,t)
  p.b(-35.3,y-1.75,3,1.8,3.5,4,'cut','Receiver cable tie slot; no receiver PCB drilling.')
  p.b(-66,y-1.75,3.9,34,3.5,1.1,'cut','Shallow underside receiver tie channel above the original Z=4 deck; 1mm plastic roof retained.')
 p.b(25,-24,z,27,48,t)
 p.b(28,-21,3,21,42,4,'cut')
 for y in [-16,-4]:p.b(27,y,z,24,3,t)
 for y in [-24,21]:p.b(20,y,z,9,3,t)
 # Lattice supports the battery; no guessed PCB holes or modifications to frame.
 for x in [-19,15]:p.b(x,24,z,4,96,t)
 for y in [30,46,78,106,116]:p.b(-19,y,z,38,4,t)
 for y in [44,76]:
  for x in [-25,19]:
   p.b(x,y,z,6,16,t);p.b(x+1.4,y+2,3,3.2,12,4,'cut','10 mm battery strap slot')
 p.b(-19,99,z,38,21,t)
 p.b(-10,102,3,20,12,4,'cut','Lighten camera attachment between the two screw bosses.')
 for x in [-12,12]:p.c(x,110,3,'drn_M2_clearance',5,note='Accessory mounting only, beyond original frame Y=104.')
 # Dedicated camera BEC platform, clear of battery's +X edge.
 for y in [65,90]:p.b(15,y,z,16,4,t)
 p.b(29,85,z,4,9,t)
 p.b(29,65,z,24,24,t)
 p.b(34,70,3,14,11,4,'cut','Strap-retained power board; no invented PCB mounting holes.')
 for y in [67,83]:p.b(34,y,3,14,2.8,4,'cut','Camera power-module tie slot')
 # Rear ladder and GPS mast; three webs limit top bridges to 7 mm.
 for x in [-11,8]:p.b(x,-84,z,3,58,t)
 for y in [-84,-64,-36]:p.b(-11,y,z,22,4,t)
 for x in [-11,-1,9]:
  p.b(x,-81,6,1.2,21,24)
  for y in [-78,-69]:p.b(x-.3,y,10,2,7,16,'cut','Seven millimeter bridge in GPS mast web.')
 p.b(-11,-82,30,22,24,1.5)
 for x in [-9,6.2]:p.b(x,-79,29.5,2.8,16,3,'cut','GPS edge strap slot; antenna center stays uncovered.')
 # Shared 35 x 38 pattern is read from the actual board/frame interface.
 for x in [-17.5,17.5]:
  for y in [-19,19]:p.c(x,y,3,'drn_M2_clearance',5,note='Existing 35 x 38 mm interface, no invented pattern.')
 # Open-electronics revision: guard and its four attachment ears are omitted.
 return p

def cap():
 p=Part('Vented_Removable_Canopy','NEW_PRINT','Roof-down printable open-sided electronics guard; 4 side-access M2 fasteners.',True)
 p.b(-58.4,-32,'drn_cap_roof_z-drn_cap_skin',116.8,64,'drn_cap_skin')
 for x in range(-52,53,8):p.b(x,-26,46, 'drn_vent_width',52,3,'cut','Roof-down through vent, no long unsupported roof bridges.')
 for x in [-58.4,55.4]:
  for y in [-28,28]:
   p.b(x,y-2,6,3,4,41.5)
   p.c(x-1,y,9.5,'drn_M2_clearance',5,axis='x')
 return p

def camera_cradle():
 p=Part('Camera_Rigid_Cradle','NEW_PRINT','Open cradle for actual 17.8 mm board edge; no camera PCB drilling. Edge ties retain it; variant inspection required.')
 p.b(-19,99,6,38,18,'drn_camera_foot_t')
 p.b(-7,106,5.5,14,10,3,'cut','Light camera foot between the fastening locations.')
 for x in [-12,12]:p.c(x,110,5,'drn_M2_clearance',5)
 p.b(-13,100,7.5,26,2,29)
 p.b(-8.5,99.5,16,17,3,16,'cut','Open rear ventilation, not a solid heat trap.')
 p.b(-7,99.5,31,18,4,8,'cut','USB-C service envelope; actual plug must meet the allocated dimensions.')
 for x in [-13,9.3]:
  p.b(x,101.5,11.32,3.7,2.5,22.5)
  p.b(x,101,11.32,3.7,3,2)
  # Vertical edge tie channels, away from central lens and USB.
 for x in [-12.7,11.0]:p.b(x,99.5,26,1.7,7,2.8,'cut','Edge-retainer cable tie; outside the actual board outline.')
 return p

def camera_retainer():
 p=Part('Camera_Edge_Retainer','NEW_PRINT','Rigid edge retainer attached to cradle by two 2.5 mm cable ties through dedicated outside-board slots.',True)
 p.b(-13,97,36.8,26,8.5,2)
 p.b(-7,99,32,18,8,7,'cut','Open USB-C service access, no clamp pressure on connector.')
 for x in [-13,8.2]:p.b(x,104.3,13.32,4.8,1.2,24.1)
 p.b(-7,99,32,18,8,7,'cut','Keep widened plug exit open after adding the edge strips.')
 for x in [-12.7,11.0]:p.b(x,99.5,26,1.7,7,2.8,'cut','Retainer-to-cradle tie alignment.')
 return p

def motor_riser():
 p=Part('Motor_Pilot_Clearance_Ring','NEW_PRINT_QTY4','3 mm pilot clearance without drilling/reprinting existing motor pads; 9 mm opposing M2 pattern.')
 p.c(0,0,0,'drn_motor_riser_OD','drn_motor_riser_t','join')
 p.c(0,0,-1,'drn_motor_pilot_clearance',5)
 for x,y in [(4.5,0),(-4.5,0),(0,4.5),(0,-4.5)]:p.c(x,y,-1,'drn_M2_clearance',5)
 return p

def main():
 parts=[carrier(),camera_cradle(),camera_retainer(),motor_riser()]
 records=[p.save() for p in parts]
 for name in ['Center_Body_175x_Print_Fix.stl','Front_Left_Arm_175x_Clean.stl','Front_Right_Arm_175x_Clean.stl','Rear_Left_Arm_175x_Clean.stl','Rear_Right_Arm_175x_Clean.stl','ESC_20mm_Adapter_35x38.stl']:
  import shutil;shutil.copy2(ROOT/'baseline/mechanical'/name,ROOT/'print'/('KEEP_EXISTING_'+name))
 plan={'units':'mm','parameters':PARAMS,'parts':records,
  'original_geometry_changed':False,'Fusion_operations_scope':'Each primitive joins/cuts only the named new-part body in its own component.',
  'mass_note':'Solid PETG estimates; slice estimates and measured printed mass are separate.'}
 (ROOT/'cad/parametric_part_plan.json').write_text(json.dumps(plan,indent=2)+'\n')
 print(json.dumps([{'part':p['id'],'solid_mass_g':round(p['solid_mass_g_PETG_1p27'],3),'bbox':p['print_bbox_mm'],'operations':len(p['operations'])} for p in records],indent=2),flush=True)

if __name__=='__main__':main()
