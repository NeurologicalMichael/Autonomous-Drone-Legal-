"""Explicitly illustrative harness routing, circular bends, physical wire ODs.

FC logical pins are sourced from the RevB netlist. Endpoints on commercial
modules are routing regions, never a guessed terminal/pin order.
"""
from pathlib import Path
import json,math,numpy as np
from cad_core import *
from OCP.GC import GC_MakeArcOfCircle
from OCP.gp import gp_Circ
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge,BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakeFace
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipe
ROOT=Path(__file__).absolute().parents[1]
data=json.loads((ROOT/'cad/assembly_components.json').read_text())
data['components']=[r for r in data['components'] if not r.get('open_wired_added')]
routes=[]

def add(identifier,label,shape,material,kind='wire',source='',assumptions='',explode=(0,0,85),extra=None):
 p=properties(shape);assert p['valid'],identifier
 fn='models/assembly_meshes/'+identifier+'.stl';mesh(shape,.045).export(ROOT/fn)
 sf='cad/components/'+identifier+'.step';step(shape,ROOT/sf)
 row={'id':identifier,'label':label,'kind':kind,'material':material,'source':source or 'New open revision; documented illustration',
  'assumptions':assumptions,'status':'ILLUSTRATIVE_WIRING' if kind=='wire' else 'PURCHASE_HARDWARE',
  'bbox_mm':p['bbox_mm'],'volume_mm3':p['volume_mm3'],'mesh':fn,'step':sf,'explode_mm':list(explode),
  'collision_check':False,'unit_conversion_only':True,'fit_scaling_applied':False,'open_wired_added':True}
 if extra:row.update(extra)
 data['components'].append(row)

def norm(v):return v/np.linalg.norm(v)
def tube(points,od,radius):
 pts=[np.array(p,float) for p in points];corners=[];actual=[]
 for i in range(1,len(pts)-1):
  v=pts[i];a=pts[i-1]-v;b=pts[i+1]-v;u=norm(a);w=norm(b);theta=math.acos(float(np.clip(u@w,-1,1)))
  if math.pi-theta<1e-5:corners.append(None);continue
  tangent=min(radius/math.tan(theta/2),np.linalg.norm(a)*.43,np.linalg.norm(b)*.43)
  rr=tangent*math.tan(theta/2);actual.append(rr)
  s=v+u*tangent;e=v+w*tangent;c=v+norm(u+w)*(rr/math.sin(theta/2))
  mid=c+norm(norm(s-c)+norm(e-c))*rr
  corners.append((s,mid,e))
 wire=BRepBuilderAPI_MakeWire();prev=pts[0]
 for i,corner in enumerate(corners,1):
  if corner is None:continue
  s,mid,e=corner
  if np.linalg.norm(s-prev)>1e-7:wire.Add(BRepBuilderAPI_MakeEdge(gp_Pnt(*prev),gp_Pnt(*s)).Edge())
  wire.Add(BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(gp_Pnt(*s),gp_Pnt(*mid),gp_Pnt(*e)).Value()).Edge());prev=e
 if np.linalg.norm(pts[-1]-prev)>1e-7:wire.Add(BRepBuilderAPI_MakeEdge(gp_Pnt(*prev),gp_Pnt(*pts[-1])).Edge())
 circ=BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(gp_Pnt(*pts[0]),gp_Dir(*norm(pts[1]-pts[0]))),od/2)).Edge()).Wire()
 pipe=BRepOffsetAPI_MakePipe(wire.Wire(),BRepBuilderAPI_MakeFace(circ).Face());pipe.Build();assert pipe.IsDone()
 shape=pipe.Shape();assert properties(shape)['valid']
 # Sum centerline from the actual solid volume / cross-sectional area.
 length=properties(shape)['volume_mm3']/(math.pi*(od/2)**2)
 return shape,min(actual) if actual else None,length

def lead(identifier,label,points,od,rad,color,logical,extra=''):
 s,bend,length=tube(points,od,rad)
 add(identifier,label,s,color,source='Illustrative physical route; RevB netlist supplies FC logical signals',
     assumptions='Commercial pad positions and mating-plug pin ordering UNKNOWN / NEEDS VERIFICATION. '+extra,
     extra={'wire_od_mm':od,'route_min_bend_radius_mm':bend,'route_length_mm':length,'logical_connection':logical})
 routes.append({'id':identifier,'label':label,'od_mm':od,'minimum_bend_radius_mm':bend,'length_mm':length,'points_mm':points,'logical_connection':logical,'pin_order_verified':False})

def bundle(prefix,points,signals,offset_axis=(1,0,0),spacing=1.0,od=.8,r=3):
 for i,(name,color,logical) in enumerate(signals):
  d=(i-(len(signals)-1)/2)*spacing*np.array(offset_axis)
  lead(prefix+'_'+name,prefix.replace('_',' ')+' / '+name,[list(np.array(p)+d) for p in points],od,r,color,logical)

# 12 phase leads. All black is conventional; color is never a channel label.
centers=json.loads((ROOT/'baseline/mechanical/Locked_Interfaces.json').read_text())['motor_centers_assembly_xy']
for pos,(x,y) in centers.items():
 sx,sy=math.copysign(1,x),math.copysign(1,y);u=norm(np.array([x,y,0.]));t=np.array([-u[1],u[0],0])
 end=np.array([x,y,5.3])-u*7.3
 points=[[sx*13,sy*10,36.8],[sx*25,sy*25,31],[sx*38,sy*42,15],[sx*58,sy*61,6.1],[sx*104,sy*108,5.5],[sx*149,sy*154,5.5],list(end)]
 for i in range(3):
  off=t*(i-1)*2.0
  lead('Phase_'+pos+'_'+str(i+1),'Motor '+pos+' phase '+str(i+1),[list(np.array(p)+off) for p in points],1.8,7,'wire_black','ESC verified channel '+pos+' → motor arbitrary phase '+str(i+1),'20 AWG extension allocation. Exchange any two phases only with power disconnected if direction requires correction.')

# Main power and one mated XT60 allocation; the pack lead exit is provisional.
bundle('Battery_to_XT60',[[-15,97.5,24],[-28,98.5,24],[-34,81,23],[-33,63.5,22]],
 [('BATp','wire_red','Battery + → XT60 +'),('BATm','wire_black','Battery - → XT60 -')],(1,0,0),4,3.0,8)
bundle('XT60_to_ESC',[[-33,49.5,22],[-32,34,27],[-26,18,38],[-14,0,37]],
 [('BATp','wire_red','XT60 + → ESC BAT+'),('BATm','wire_black','XT60 - → ESC BAT-')],(0,0,1),4,3.0,7)
xt=box(-40,49,17.5,14,15,9)
for x in [-36,-30]:xt=cut(xt,cylinder(x,48.8,22,1.6,15.4,(0,1,0)))
add('XT60_Mated_Envelope','XT60 mated power connector allocation',xt,'connector_yellow','connector',
    assumptions='14 x 15 x 9 mm allocated reconstruction; use actual connector dimensions and polarity markings. Not manufacturer STEP.')
# Capacitor sits clear of the PCB and is strapped to the rear of the stack.
cap=cylinder(18,-15,34,3.2,12)
add('ESC_Capacitor','Included ESC capacitor allocation',cap,'capacitor','electronics',assumptions='Allocated 6.4 x 12 mm can. Use supplied capacitor rating/size; 4S requires adequate voltage headroom. Do not infer value or rating from this geometry.')
bundle('ESC_capacitor',[[18,-15,34],[20,-18,32],[18,-20,33],[13,-14,36]],
 [('plus','wire_red','ESC capacitor + → ESC BAT+'),('minus','wire_black','ESC capacitor - → ESC BAT-')],(1,0,0),1.3,.75,2)
bundle('Flight_Buck_Input',[[-28,22,36],[-31,-2,28],[-30,-34,25],[28,-34,25],[43,-25,15],[43,-13,10]],
 [('VIN','wire_red','Battery + branch → Pololu VIN'),('GND','wire_black','Battery - branch → Pololu GND')],(0,0,1),1.8,1.5,5)
bundle('Flight_Buck_Output',[[35,-12,10],[29,-22,21],[26,-27,24],[-23,-27,24],[-27,3,24],[-18,11,21]],
 [('5V','wire_red','Pololu 5V → J6.1'),('GND','wire_black','Common GND → J6.2')],(0,0,1),1.2,1.,4)
lead('Battery_Sense','Battery voltage sensing',[[-28,23,34],[-28,14,25],[-23,11,22],[-17.5,11,21]],.75,3,'wire_orange','Battery + → J6.3 BAT_RAW; sensing only')
bundle('Camera_Buck_Input',[[-29,31,28],[-25,29,17],[29,29,17],[57,47,13],[57,79,10],[50,82,9]],
 [('VIN','wire_red','Battery + branch → camera BEC VIN'),('GND','wire_black','Battery - branch → camera BEC GND')],(0,0,1),1.8,1.5,5)
bundle('Camera_5V',[[45,84,10],[54,88,12],[50,97,16],[23,109,22],[8.5,106.8,24]],
 [('5V','wire_red','Camera BEC 5V → SS14 anode; SS14 cathode → XIAO 5V pad'),('GND','wire_black','Camera BEC GND → XIAO GND')],(0,0,1),4.5,1.,4)
diode=move(rotate(box(-1.9,-3.2,-1.65,3.8,6.4,3.3),math.degrees(math.acos(9/math.sqrt(113))),(1,0,1)),51.1,94.4,12.6)
add('Camera_SS14','SS14 diode under insulated camera feed',diode,'heatshrink','electronics',
    source='Diodes Inc SMA package drawing https://www.diodes.com/assets/Package-Files/SMA.pdf; Seeed external-5V diode guidance',
    assumptions='Insulated envelope6.4x3.8x3.3mm contains SMA maximum lead/body envelope5.59x2.92x2.40mm. Orientation and soldered lead ends are illustrative. Cathode stripe to XIAO5V.')

# Signal harness colors are a visual legend, not a commercial cable pin map.
bundle('FC_ESC',[[0,22,21],[0,29,24],[0,31,33],[0,24,39],[0,14.5,37]],
 [('M1','wire_white','J3.1 → verified ESC signal1'),('M2','wire_yellow','J3.2 → verified ESC signal2'),('M3','wire_green','J3.3 → verified ESC signal3'),('M4','wire_blue','J3.4 → verified ESC signal4'),('GND','wire_black','J3.5 → ESC signal GND')],(1,0,0),.9,.75,3)
bundle('Receiver_iBUS',[[-48,-27,15],[-48,-35,24],[-22,-37,25],[27,-37,25],[29,-16,25],[19,-7.5,21]],
 [('5V','wire_red','J8.1 → receiver +5V'),('GND','wire_black','J8.2 → receiver GND'),('iBUS','wire_yellow','Receiver servo iBUS output → J8.3')],(0,0,1),1.,.8,4)
bundle('GPS_UART',[[0,-62.5,33],[0,-52,33],[-13,-42,27],[-27,-29,25],[-25,-4,25.5],[-19,-2,21]],
 [('5V','wire_red','J4.1 → GPS 5V'),('GND','wire_black','J4.2 → GPS GND'),('TX','wire_blue','GPS TX → J4.3'),('RX','wire_green','J4.4 → GPS RX')],(1,0,0),.9,.75,4)
bundle('GPS_Compass',[[3,-62.5,33],[3,-49,32],[-14,-39,26],[-29,-32,25],[-23,-24,22],[-9.5,-19,21]],
 [('SCL','wire_yellow','GPS actual compass SCL → J9.3'),('SDA','wire_white','GPS actual compass SDA → J9.4')],(0,0,1),.9,.75,4)

# Retention loops are allocated flexible shapes; they do not create PCB holes.
straps=[]
for y in [52,84]:
 outer=prism([(x,y-5,z) for x,z in [(-29,-6.5),(29,-6.5),(29,7),(23,11),(23,42.7),(-23,42.7),(-23,11),(-29,7)]],(0,10,0))
 inner=prism([(x,y-5.5,z) for x,z in [(-28,-5.5),(28,-5.5),(28,6.4),(22,10.4),(22,41.7),(-22,41.7),(-22,10.4),(-28,6.4)]],(0,11,0))
 straps.append(cut(outer,inner))
add('Battery_Straps','Two 10 mm battery straps',compound(straps),'strap','retention',
    assumptions='Two 10 x 250 mm hook-and-loop straps; approximately 200 mm routed path plus at least 30 mm overlap. Lower legs wrap outside the original deck; do not force a strap through the solid frame. Flexible contact/compression and rounded corners are illustrative.')
ties=[]
for pos,(x,y) in centers.items():
 u=norm(np.array([x,y]));angle=math.degrees(math.atan2(-u[0],u[1]))
 for r in [95,180]:
  s=cut(box(-11.5,-1.25,-6,23,2.5,13.6),box(-10.7,-2,-5.2,21.4,4,12))
  ties.append(move(rotate(s,angle),*(u*r),0))
add('Motor_Harness_Ties','Eight arm harness cable ties',compound(ties),'strap','retention',assumptions='2.5 x 100 mm nylon ties, two per arm. Flexible tightening/contact not simulated.')
rx_ties=[]
for y in [-16,16]:
 rx_ties.append(cut(box(-66.1,y-1.25,4.1,32,2.5,21.3),box(-65.3,y-2,4.9,30.4,4,19.7)))
add('Receiver_Retention','Two receiver ties',compound(rx_ties),'strap','retention',assumptions='Two 2.5 x 150 mm ties through shallow underside carrier channels and outside-board slots, above the original frame deck. No holes in receiver PCB/case.')
camera_ties=[]
for sign in [-1,1]:
 # Slots have their 2.8 mm height along Z; tie band is 2.5 mm wide here.
 outer=box(11.25,98.5,26.15,3.4,8.7,2.5);inner=box(12.05,99.3,25.9,1.8,7.1,3)
 s=cut(outer,inner)
 if sign<0:s=rotate(s,180,(0,1,0),(0,0,27.4))
 camera_ties.append(s)
add('Camera_Edge_Ties','Two camera edge-retainer ties',compound(camera_ties),'strap','retention',assumptions='2.5 x 100 mm nylon ties through the outside-board channels; camera variant and actual tie head need physical verification.')

# Short visible antenna routes retain optical and prop clearance. Actual coax
# lengths/active portions are supplied antenna dimensions, not cut-to-fit.
lead('Receiver_Antenna_1','Receiver antenna route 1',[[-64,-15,19],[-72,-20,24],[-77,-40,30],[-99,-53,30],[-126,-53,30]],.9,6,'wire_black','Receiver integral coax antenna 1; representative route only','Do not trim coax. Actual supplied antenna exit/length/active segment must be measured; secure approximately orthogonal active ends.')
lead('Receiver_Antenna_2','Receiver antenna route 2',[[-64,14,19],[-72,20,27],[-84,20,33],[-85,17,44],[-85,17,66]],.9,6,'wire_black','Receiver integral coax antenna 2; representative route only','Allocated active-end placement, no RF range/coexistence verification.')
lead('Camera_Antenna_Coax','XIAO antenna coax route',[[6,107,29],[16,109,34],[28,109,35],[32,108,33]],.8,3,'wire_black','XIAO antenna connector → supplied 2.4GHz antenna; representative route')
add('Camera_Antenna','Supplied XIAO antenna allocation',box(31,100,23,1,10,24),'antenna','electronics',assumptions='24 x 10 mm allocated FPC antenna, not a measured current-batch part. Secure away from camera optics and battery metal; verify RF coexistence with the 2.4GHz RC system.')

data['wiring_status']='ILLUSTRATIVE GEOMETRY; FC logical pins from RevB netlist; commercial pad order not verified'
(ROOT/'cad/assembly_components.json').write_text(json.dumps(data,indent=2)+'\n')
(ROOT/'docs/wire_routes.json').write_text(json.dumps({'units':'mm','color_is_not_pin_order':True,'routes':routes},indent=2)+'\n')
print('Built',len(routes),'wire routes;',len(data['components']),'assembly groups',flush=True)
