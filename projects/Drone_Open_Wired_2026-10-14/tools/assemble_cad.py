"""Full nominal hardware assembly in millimeters. Sources/assumptions per item.

All frame and vendor geometry uses rigid transforms. Reconstructed hardware is
explicitly marked. Printed parts come from the independently checked part plan.
"""
from pathlib import Path
import json,math
from cad_core import *
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge,BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakePolygon
from OCP.Geom import Geom_Ellipse
from OCP.gp import gp_Elips
ROOT=Path(__file__).absolute().parents[1]
registry=[];shapes={}
(ROOT/'models/assembly_meshes').mkdir(exist_ok=True)
(ROOT/'cad/components').mkdir(exist_ok=True)

def add(identifier,label,shape,kind,material,source,assumptions='',explode=(0,0,0),print_label='HARDWARE',check=True):
 props=properties(shape);assert props['valid'],identifier
 filepath='models/assembly_meshes/'+identifier+'.stl';mesh(shape,.065).export(ROOT/filepath)
 step(shape,ROOT/'cad/components'/(identifier+'.step'))
 registry.append({'id':identifier,'label':label,'kind':kind,'material':material,'source':source,
  'assumptions':assumptions,'status':print_label,'bbox_mm':props['bbox_mm'],'volume_mm3':props['volume_mm3'],
  'mesh':filepath,'step':'cad/components/'+identifier+'.step','explode_mm':list(explode),'collision_check':check,
  'unit_conversion_only':True,'fit_scaling_applied':False})
 shapes[identifier]=shape

def hex_nut(x,y,z,af,h,hole,axis='z'):
 r=af/math.sqrt(3);s=prism([(r*math.cos(i*math.pi/3),r*math.sin(i*math.pi/3),0) for i in range(6)],(0,0,h))
 s=cut(s,cylinder(0,0,-.1,hole/2,h+.2))
 if axis=='x':s=rotate(s,90,(0,1,0))
 if axis=='y':s=rotate(s,-90,(1,0,0))
 return move(s,x,y,z)
def washer(x,y,z,od,id,t,axis='z'):
 return cut(cylinder(x,y,z,od/2,t,{'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[axis]),
            cylinder(x,y,z,id/2,t,{'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[axis]))

def blade(cw=False):
 loft=BRepOffsetAPI_ThruSections(True,True,.001)
 for radius,chord in [(3,4),(7,7),(16,11),(28,13.4),(40,10),(48,5),(51.15,.15)]:
  twist=math.atan(60.96/(2*math.pi*radius))*(-1 if cw else 1)
  section=BRepBuilderAPI_MakePolygon()
  for j in range(12):
   a=j*math.tau/12;yy=chord/2*math.cos(a);zz=min(.36,chord/4)*math.sin(a)
   section.Add(gp_Pnt(radius,yy*math.cos(twist)-zz*math.sin(twist),18.3+yy*math.sin(twist)+zz*math.cos(twist)))
  section.Close();loft.AddWire(section.Wire())
 loft.Build();assert loft.IsDone();return loft.Shape()

def main():
 frame=readstep(ROOT/'baseline/mechanical/Drone_Modular_175x_Printable_Joints_MASTER.step')
 for solid in solids(frame):
  b=properties(solid)['bbox_mm'];x=(b[0]+b[3])/2;y=(b[1]+b[4])/2
  center=properties(solid)['volume_mm3']>40000
  name='Center_Body' if center else ('Arm_'+('N' if y>0 else 'S')+('E' if x>0 else 'W'))
  add(name,name.replace('_',' '),solid,'frame','frame','Unchanged authoritative printable-joint master STEP',
      explode=(0,0,-35) if center else (math.copysign(100,x),math.copysign(100,y),-15),print_label='KEEP_EXISTING')
 plan=json.loads((ROOT/'cad/parametric_part_plan.json').read_text())
 for p in plan['parts']:
  if p['id']=='Motor_Pilot_Clearance_Ring':continue
  exp={'Electronics_Carrier':(0,0,65),'Vented_Removable_Canopy':(0,0,380),'Camera_Rigid_Cradle':(0,100,75),'Camera_Edge_Retainer':(0,130,110)}[p['id']]
  add(p['id'],p['id'].replace('_',' '),readstep(ROOT/'cad'/(p['id']+'.step')),'casing' if 'Canopy' in p['id'] else 'printed','casing' if 'Canopy' in p['id'] else 'printed',
      'New parametric operation plan; scoped Fusion replay',p['description'],exp,p['label'])
 fc=move(readstep(ROOT/'baseline/mechanical/Controller_RevB.step'),z=12)
 add('Flight_Controller','Custom STM32F405 RevB flight controller',fc,'electronics','pcb','Corrected RevB populated controller STEP, 47 exact BOM components',
     'USB/SWD use documented clearance envelopes, not vendor-detail CAD.',(0,0,130))
 add('ESC_Adapter','20 mm ESC adapter',move(readstep(ROOT/'baseline/mechanical/ESC_20mm_Adapter_35x38.step'),z=28.6),'printed','printed',
     'Preserved RevB accessory STEP; 35 x 38 and 20 x 20 mm patterns','Actual ESC revision must decide M2/M3 hardware.',(0,0,195),'KEEP_EXISTING_DESIGN')
 # ESC is explicitly a reconstructed M3-revision representation within the
 # conservative 27 x 29 x 7.6 mm planning envelope, not vendor pad geometry.
 esc=box(-13.5,-14.5,33.6,27,29,1.2)
 for x in [-10,10]:
  for y in [-10,10]:esc=cut(esc,cylinder(x,y,33.5,1.6,1.4))
 add('ESC_PCB','JHEMCU EM40A 4-in-1 ESC',esc,'electronics','pcb','BOM and documented 27 x 29 x 7.6 mm envelope, 20 mm mounting pitch',
     'Reconstructed M3 hole revision. Listing conflicts and actual pad order remain unverified.',(0,0,245))
 fets=[]
 for side in [-1,1]:
  for i in range(6):fets.append(box(-10.8+i*3.6,side*5.8-2,34.8,3,4,1.4))
 fets.append(box(-4,-3,34.8,8,6,1.8))
 add('ESC_Components','ESC components - illustrative layout',compound(fets),'detail','chip','Reconstructed appearance within documented ESC envelope',
     'No physical pad or component-layout claim.',(0,0,245),check=False)
 # Battery and radio retain conservative dimensions from the accepted BOM.
 add('Battery','RDQ 4S 850mAh XT60 battery',box(-16,34.5,9,32,61,31),'electronics','battery','BOM conservative 32 x 61 x 31 mm envelope',
     'Manufacturer/seller dimension conflict; received pack, wires and connector require measurement.',(0,140,95))
 add('Battery_Foam','3 mm battery foam',compound([box(-15,35,6,5,60,3),box(10,35,6,5,60,3)]),'mount','foam','Specified cut foam pads',
     'Foam compression not modeled.',(0,140,95),check=False)
 rx=box(-55.5,-25,7,28,50,17)
 add('Receiver','FlySky FS-iA6B receiver',rx,'electronics','receiver','Conservative RevB 28 x 50 x 17 mm envelope; official unit is 47 x 26.2 x 15 mm',
     'Actual connectors/antenna exits and servo iBUS label require receiving inspection.',(-125,0,110))
 pins=[]
 for x in [-51,-48.5,-46,-43.5,-41,-38.5,-36,-33.5]:
  for z in [10,12.5,15]:pins.append(box(x,-28,z, .65,3,.65))
 add('Receiver_Headers','Receiver header appearance',compound(pins),'detail','metal','Illustrative servo-header appearance',
     'Not a verified pin map; confirm actual case labels.',(-125,0,110),check=False)
 pololu=move(readstep(ROOT/'models/Pololu_D24V5Fx.step'),x=32,y=-15,z=7)
 add('Flight_5V_Buck','Pololu D24V5F5 flight supply',pololu,'electronics','pcb','Official Pololu D24V5Fx STEP downloaded without scaling',
     'Power-rail load/thermal performance remains physically untested.',(100,-40,130))
 # Camera has a separate rail, preserving the existing 500mA flight supply.
 bec=box(20,69,7,16,18,1)
 add('Camera_BEC','RUSH 5V 2A camera-only BEC',bec,'electronics','pcb','Official RUSH 6-30 V / 5 V 2 A product; $3.99 listing',
     '16 x 18 x 5 mm is an allocated receiving envelope. Manufacturer outer dimensions were not stated; strap mounting remains adjustable.',(95,70,100))
 add('Camera_BEC_Inductor','Camera BEC component envelope',box(21.5,71,8,10,10,4),'detail','inductor','Illustrative within allocated BEC envelope',
     'Measure actual module before assembly.',(95,70,100),check=False)
 # Official XIAO model is rotated only, using its real board geometry.
 # The public archive depicts an earlier camera revision; current shipping
 # OV5640/OV3660 variants must be inspected, especially flex/heat sink.
 xiao=move(rotate(readstep(ROOT/'models/XIAO_manufacturer/Seeed Studio XIAO-ESP32-S3-Sense.step'),90,(0,1,0)),x=6.1114,y=103,z=25.6)
 add('Camera_Compute','Seeed XIAO ESP32-S3 Sense camera + compute',xiao,'electronics','camera','Official Seeed STEP, rigid 90-degree Y rotation and translation',
     'Legacy camera model. Current OV5640/OV3660 batch, lens and folded flex require verification; PCB holes are not invented.',(0,155,145))
 # Visible patch representation keeps the antenna top exposed.
 gps_board=box(-6,-79.5,32,12,17,1)
 add('GPS_Board','Flywoo GM10 Nano V3 with compass',gps_board,'electronics','pcb','Manufacturer external dimensions 12 x 17 x 5 mm',
     'Reconstructed board/antenna split is illustrative; actual pin labels and sensor orientation require inspection.',(0,-120,180))
 add('GPS_Antenna','GPS ceramic antenna',box(-5.25,-78.5,33,10.5,15,4),'electronics','ceramic','Reconstructed within official overall GPS envelope',
     'Antenna split/detail is assumed, no full sky/RF guarantee.',(0,-120,180))
 # Existing stack hardware; lower spacers become 6mm because carrier adds 2mm.
 stack=[]
 for x in [-17.5,17.5]:
  for y in [-19,19]:
   stack.extend([cylinder(x,y,-5,1,40),cylinder(x,y,-7,1.9,2),hex_nut(x,y,30.9,4,1.6,2),washer(x,y,30.6,5,2.2,.3)])
   add('Stack_Spacer_'+str(x)+'_'+str(y),'6 mm + 15 mm insulating FC spacers',compound([washer(x,y,6,4,2.2,6),washer(x,y,13.6,4,2.2,15)]),'mount','spacer',
       'Exact 35 x 38 mm existing pattern; 6 mm lower and 15 mm upper spacer lengths','No thread or compression simulation.',(0,0,130))
 add('FC_Stack_Fasteners','Four M2 x 40 stack bolts, nuts and washers',compound(stack),'fastener','metal','M2 x 40; head diameter 3.8, height 2; M2 AF4 x 1.6 nuts; 0.3 mm washers',
     'Ideal shanks, no helical thread. Nominal tip 2.5 mm beyond washer/nut stack.',(0,0,95),check=False)
 esc_mount=[]
 for x in [-10,10]:
  for y in [-10,10]:
   esc_mount.extend([cylinder(x,y,28.6,1.5,10),cylinder(x,y,26.95,2.85,1.65),washer(x,y,30.6,5,3.2,3),washer(x,y,34.8,7,3.2,.5),hex_nut(x,y,35.3,5.5,2.4,3)])
 add('ESC_Fasteners','Four M3 x 10 ESC mounting sets',compound(esc_mount),'fastener','metal','M3 revision: M3x10, 3mm OD5 ID3.2 spacers, 0.5mm washers, AF5.5 x2.4 nuts',
     'M2 ESC revisions require measured insulating bushings/substitute screws, not assumed compatibility.',(0,0,210),check=False)
 # Six side/foot retention screws; all are on new parts only.
 lid=[]
 for sign in [-1,1]:
  for y in [-28,28]:
   shaft=cylinder(48.7,y,9.5,1,10,axis=(1,0,0));head=cylinder(58.7,y,9.5,1.9,2,axis=(1,0,0))
   nut=hex_nut(50.4,y,9.5,4,1.6,2,axis='x');w=washer(58.4,y,9.5,5,2.2,.3,axis='x')
   if sign<0:shaft=rotate(shaft,180,(0,0,1));head=rotate(head,180,(0,0,1));nut=rotate(nut,180,(0,0,1));w=rotate(w,180,(0,0,1))
   lid.extend([shaft,head,nut,w])
 add('Canopy_Fasteners','Four side-access M2 x 10 canopy screws',compound(lid),'fastener','metal','M2x10; M2 AF4x1.6 nuts and 0.3mm washers',
     'Nominal 6.4 mm plastic grip + 0.3 washer + 1.6 nut; 1.7 mm tip projection.',(110,0,220),check=False)
 camera_bolts=[]
 for x in [-12,12]:camera_bolts.extend([cylinder(x,110,.3,1,8),cylinder(x,110,8.3,1.9,2),hex_nut(x,110,2.4,4,1.6,2),washer(x,110,8,5,2.2,.3)])
 add('Camera_Foot_Fasteners','Two M2 x 8 camera cradle screws',compound(camera_bolts),'fastener','metal','M2x8; AF4x1.6 nuts and 0.3mm washers',
     'Fasteners beyond original Y=104 frame end. Nominal 4 mm plastic grip and 2.1 mm tip projection.',(0,100,65),check=False)
 # Motors and props. Ring avoids the proven rear-pilot/frame interference.
 centers=json.loads((ROOT/'baseline/mechanical/Locked_Interfaces.json').read_text())['motor_centers_assembly_xy']
 riser=readstep(ROOT/'cad/Motor_Pilot_Clearance_Ring.step');counter=0
 for position,(x,y) in centers.items():
  counter+=1;v=(math.copysign(95,x),math.copysign(95,y),45)
  add('Motor_Riser_'+position,'3 mm motor pilot clearance ring',move(riser,x,y,0),'printed','printed','New ring, 9 mm opposing M2 pattern',
      'Received motor pilot and screw depth need confirmation.',v,'NEW_PRINT')
  base=fuse(cylinder(0,0,3,7.15,4.2),cylinder(0,0,1.8,2.5,1.2))
  for hx,hy in [(4.5,0),(-4.5,0),(0,4.5),(0,-4.5)]:base=cut(base,cylinder(hx,hy,2.9,1,2.1))
  add('Motor_Base_'+position,'EX1404 2750KV base '+position,move(base,x,y),'motor','motor_base','Manufacturer dimension drawing: OD17.8, body12.2, pilot5x1.2, base4M2 on9mm',
      'Reconstructed solid. Winding, casting and bearing detail approximate.',(v[0],v[1],v[2]+20))
  bell=cut(cylinder(0,0,7.2,8.9,8),cylinder(0,0,7.1,6.3,6.1))
  for a in [0,90,180,270]:bell=cut(bell,move(cylinder(0,0,13.1,1,2.2),2.5*math.cos(math.radians(a)),2.5*math.sin(math.radians(a)),0))
  bell=fuse(bell,cylinder(0,0,13.2,.75,6.2))
  angle=25 if x*y>0 else -25
  add('Motor_Bell_'+position,'EX1404 rotor bell '+position,move(rotate(bell,angle),x,y),'motor','motor_bell','Manufacturer OD17.8 and dimensional drawing',
      'Vent/web and winding details are not vendor CAD.',(v[0],v[1],v[2]+20))
  prop=cylinder(0,0,15.2,4,5.5);bl=blade(cw=position in ['rear_right','front_left'])
  prop=fuse(fuse(prop,bl),rotate(bl,180))
  prop=cut(prop,cylinder(0,0,15.1,.75,5.7))
  for px in [-2.5,2.5]:prop=cut(prop,cylinder(px,0,15.1,1.05,5.7))
  prop=move(rotate(prop,angle),x,y)
  add('Propeller_'+position,'Gemfan 4024 '+position,prop,'propeller','prop','Official 102.3 mm disk, 5.5 mm hub thickness, 1.5 mm center, 2.4 inch pitch',
      'Blade outline/twist/airfoil and outer screw holes reconstructed for presentation. Verify received hub and screw engagement; not a prop manufacturing model.',(v[0],v[1],v[2]+85))
  bolts=[]
  for hx,hy in [(4.5,0),(-4.5,0),(0,4.5),(0,-4.5)]:
   bolts.extend([cylinder(x+hx,y+hy,-5.5,1,10),cylinder(x+hx,y+hy,-7.5,1.9,2),washer(x+hx,y+hy,-5.5,5,2.2,.5)])
  add('Motor_Fasteners_'+position,'Four M2 x 10 motor screws and 0.5 mm washers',compound(bolts),'fastener','metal',
      '5 mm frame + 3 mm ring + 0.5 mm washer; nominal thread insertion 1.5 mm',
      'Measure maximum safe thread depth and actual washer/print thickness before tightening.',v,check=False)
  propbolts=[]
  for px in [-2.5,2.5]:
   ps=compound([cylinder(px,0,13.7,1,7),cylinder(px,0,20.7,1.9,1.5)])
   propbolts.append(move(rotate(ps,angle),x,y))
  add('Prop_Fasteners_'+position,'Two M2 x 7 candidate T-mount screws',compound(propbolts),'fastener','metal','Nominal 5.5 mm prop hub + 1.5 mm motor thread engagement',
      'Receiving check must confirm prop outer holes, actual hub thickness and motor top-thread depth before using this screw length.',(v[0],v[1],v[2]+90),check=False)
 # Horizontal joint hardware follows exact preserved CAD axes and 14.5 mm grip.
 joint=[]
 for position,(x,y) in centers.items():
  length=math.hypot(x,y);ux,uy=x/length,y/length;dx,dy=uy,-ux
  for radius in [60.4,70.4]:
   cx,cy=ux*radius,uy*radius
   joint.extend([cylinder(cx-7.75*dx,cy-7.75*dy,-1,1.5,20,axis=(dx,dy,0)),
                 cylinder(cx-9.4*dx,cy-9.4*dy,-1,2.85,1.65,axis=(dx,dy,0))])
   for shape,along in [(washer(0,0,0,7,3.2,.5),-7.75),(hex_nut(0,0,0,5.5,4,3),7.25)]:
    joint.append(move(rotate(shape,90,(-dy,dx,0)),cx+along*dx,cy+along*dy,-1))
 add('Arm_Joint_Hardware','Eight M3 x 20 arm joint sets',compound(joint),'fastener','metal','Preserved joint interface: 14.5 grip, 0.5 washer, 4mm AF5.5 nyloc; 1mm tip beyond nut',
     'Ideal thread/shank geometry; purchased fastener dimensions and clamping remain receiving checks.',(0,0,-85),check=False)
 out={'units':'mm','coordinate_system':'+Y forward, +Z up; original motor centers unchanged','components':registry,
  'frame_source_sha256':json.loads((ROOT/'verification/baseline_inspection.json').read_text())['frame_STEP']['sha256'],
  'hardware_model_scaling':'NONE; only millimeter-to-meter unit conversion in presentation exports',
  'camera_choice':{'part':'Seeed XIAO ESP32-S3 Sense SKU113991115','price_usd':13.99,'scope':'Video capture/stream and small embedded inference. Existing Windows PC handles larger vision models; STM32 handles GPS missions.'},
  'camera_power':{'part':'RUSH Micro BEC 6-30V to5V2A','price_usd':3.99,'separate_from_flight_supply':True,'additional':'SS14 Schottky diode on 5V-pad feed per Seeed guidance; exact price unquoted.'}}
 (ROOT/'cad/assembly_components.json').write_text(json.dumps(out,indent=2)+'\n')
 step(compound(shapes.values()),ROOT/'cad/Drone_Assembly_Casing_Engineering.step')
 print('Nominal assembly generated:',len(registry),'named components; frame source remains unchanged.',flush=True)

if __name__=='__main__':main()
