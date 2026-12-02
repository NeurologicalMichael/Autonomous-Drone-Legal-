"""Isolated exact-BRep repair. Does not connect to, open, or change any Fusion session."""
from pathlib import Path
import json, math
from OCP.STEPControl import STEPControl_Reader, STEPControl_Writer, STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE, TopAbs_OUT, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS, TopoDS_Compound
from OCP.BRep import BRep_Builder
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir, gp_Vec, gp_Trsf, gp_Ax1
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakePrism, BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'revised';OUT.mkdir(exist_ok=True)
SIGNS={'Arm_NE':(1,1),'Arm_NW':(-1,1),'Arm_SW':(-1,-1),'Arm_SE':(1,-1)}
R=math.hypot(85,88)

def explore(shape,kind):
 e=TopExp_Explorer(shape,kind);result=[]
 while e.More():result.append(e.Current());e.Next()
 return result

def volume(shape):
 p=GProp_GProps();BRepGProp.VolumeProperties_s(shape,p);return abs(p.Mass())

def com(shape):
 p=GProp_GProps();BRepGProp.VolumeProperties_s(shape,p);a=p.CentreOfMass();return [a.X(),a.Y(),a.Z()]

def boolop(cls,a,b):
 operation=cls(a,b);operation.SetRunParallel(False);operation.Build()
 assert operation.IsDone(),cls.__name__
 return operation.Shape()

def common(a,b):return boolop(BRepAlgoAPI_Common,a,b)
def cut(a,b):return boolop(BRepAlgoAPI_Cut,a,b)
def fuse(a,b):return boolop(BRepAlgoAPI_Fuse,a,b)

def basis(signs):
 sx,sy=signs;u=(sx*85/R,sy*88/R,0);t=(-u[1],u[0],0);return u,t

def point(u,t,r,q,z):return gp_Pnt(u[0]*r+t[0]*q,u[1]*r+t[1]*q,z)

def box(u,t,r0,r1,q0,q1,z0,z1):
 ax=gp_Ax2(point(u,t,r0,q0,z0),gp_Dir(0,0,1),gp_Dir(*u))
 return BRepPrimAPI_MakeBox(ax,r1-r0,q1-q0,z1-z0).Shape()

def cylinder(u,t,r,q0,q1,z,rad):
 return BRepPrimAPI_MakeCylinder(gp_Ax2(point(u,t,r,q0,z),gp_Dir(*t)),rad,q1-q0).Shape()

def step(shape,path):
 w=STEPControl_Writer();assert w.Transfer(shape,STEPControl_AsIs)==IFSelect_RetDone
 assert w.Write(str(path))==IFSelect_RetDone

r=STEPControl_Reader();assert r.ReadFile(str(ROOT/'baseline/Drone_Modular_175x_Clean_Joints_MASTER.step'))==IFSelect_RetDone
r.TransferRoots();solids=[TopoDS.Solid_s(s) for s in explore(r.OneShape(),TopAbs_SOLID)];assert len(solids)==5
center=max(solids,key=volume);parts={'Center_Body':center}
for s in solids:
 if s.IsSame(center):continue
 x,y,z=com(s);name=next(n for n,sign in SIGNS.items() if (1 if x>0 else -1,1 if y>0 else -1)==sign)
 parts[name]=s
old=center;caps=[];details=[]
for name,signs in SIGNS.items():
 u,t=basis(signs)
 # Exact cross-section of existing stem/fork above all hardware features.
 # The two bore crowns stop at Z=1.404; keys are below Z=-1.3.
 band=common(old,box(u,t,49.0,75.4,-7.25,7.25,2.4,2.401))
 faces=[]
 for f0 in explore(band,TopAbs_FACE):
  f=TopoDS.Face_s(f0);s=BRepAdaptor_Surface(f)
  if s.GetType()==GeomAbs_Plane:
   pl=s.Plane()
   if abs(pl.Axis().Direction().Z())>.999999 and abs(pl.Location().Z()-2.4)<1e-5:faces.append(f)
 assert len(faces)==1,(name,'section floor faces',len(faces))
 cap=BRepPrimAPI_MakePrism(faces[0],gp_Vec(0,0,1.6)).Shape()
 assert BRepCheck_Analyzer(cap).IsValid()
 caps.append(cap);center=fuse(center,cap)
 details.append({'joint':name,'roof_plane_old_mm':3.0,'roof_plane_new_mm':4.0,'fork_local_r_mm':[55.4,75.4],'cap_starts_r_mm':49.0,'exact_section_z_mm':2.4,'added_volume_mm3':volume(cut(cap,old))})
assert BRepCheck_Analyzer(center).IsValid() and len(explore(center,TopAbs_SOLID))==1
root_lands=[]
# Four inherited lower-carrier ledges have up to 3.85 mm lateral overhang
# in the deck-down orientation. Raise their exact footprints to the bed plane.
# The smallest lip is only 0.545 mm2, but projects 1.4 mm beyond the prior layer.
for f0 in explore(old,TopAbs_FACE):
 f=TopoDS.Face_s(f0);surface=BRepAdaptor_Surface(f)
 if surface.GetType()!=GeomAbs_Plane:continue
 pl=surface.Plane();normal_z=pl.Axis().Direction().Z()*(-1 if f.Orientation()==TopAbs_REVERSED else 1)
 if normal_z<.999999 or abs(pl.Location().Z())>1e-5:continue
 props=GProp_GProps();BRepGProp.SurfaceProperties_s(f,props)
 if props.Mass()<.1:continue
 land=BRepPrimAPI_MakePrism(f,gp_Vec(0,0,4)).Shape()
 assert BRepCheck_Analyzer(land).IsValid()
 center=fuse(center,land);caps.append(land)
 pos=props.CentreOfMass()
 root_lands.append({'footprint_area_mm2':props.Mass(),'native_top_z_mm':4,'native_bottom_z_mm':0,'centroid_xy_mm':[pos.X(),pos.Y()]})
assert len(root_lands)==4
assert BRepCheck_Analyzer(center).IsValid() and len(explore(center,TopAbs_SOLID))==1
parts['Center_Body']=center
assert volume(cut(old,center))<1e-5,'Source material unexpectedly removed'
protected_delta=0
for signs in SIGNS.values():
 u,t=basis(signs);protected=box(u,t,55.4,75.4,-12,12,-10,2.39)
 protected_delta=max(protected_delta,volume(cut(common(center,protected),common(old,protected))))
assert protected_delta<1e-5
# Original PCB/electronics region is unchanged in both directions.
core=box((1,0,0),(0,1,0),-23.5,23.5,-25.5,25.5,-10,10)
assert volume(cut(common(center,core),common(old,core)))<1e-5
pairs=[]
for i,(an,a) in enumerate(parts.items()):
 for bn,b in list(parts.items())[i+1:]:
  v=volume(common(a,b));assert v<1e-5,(an,bn,v);pairs.append([an,bn,v])
axes=[];hardware=[];contact=[]
for name,signs in SIGNS.items():
 u,t=basis(signs)
 for r0 in [60.4,70.4]:
  for q in [-7.2,-6,-4.4,0,4.4,6,7.2]:
   for dr,dz in [(0,0),(.15,0),(-.15,0),(0,.15),(0,-.15)]:
    for b in [center,parts[name]]:
     assert BRepClass3d_SolidClassifier(b,point(u,t,r0+dr,q,-1+dz),1e-7).State()==TopAbs_OUT
  axes.append({'joint':name,'r_mm':r0,'z_mm':-1,'axis':t,'core_diameter_mm':3.4,'aligned':True})
  for label,q0,q1,rad in [('head',-9.4,-7.75,2.85),('washer',-7.75,-7.25,3.5),('nut',7.25,11.25,5.5/math.sqrt(3)),('screw',-7.75,12.25,1.5),('driver_access',-30,-9.4,1.0)]:
   tool=cylinder(u,t,r0,q0,q1,-1,rad);v=max(volume(common(b,tool)) for b in parts.values())
   assert v<1e-5,(name,label,r0,v);hardware.append([name,r0,label,v])
 for q in [-5.95,5.95]:
  for radial in [56.5,60.4,65,70.4,73.5]:
   # Direct contact to bed after deck-down rotation: slice just below roof.
   assert BRepClass3d_SolidClassifier(center,point(u,t,radial,q,3.99),1e-7).State()!=TopAbs_OUT
  contact.append({'joint':name,'prong_center_q_mm':q,'first_material_print_Z_mm':0,'bed_contact_samples_pass':True})
# STEP master stays in assembly coordinates; no changes to the four arms.
builder=BRep_Builder();compound=TopoDS_Compound();builder.MakeCompound(compound)
for b in parts.values():builder.Add(compound,b)
step(compound,OUT/'Drone_Modular_175x_Printable_Joints_MASTER.step')
step(center,OUT/'Center_Body_175x_Print_Fix.step')
cap_compound=TopoDS_Compound();builder.MakeCompound(cap_compound)
for b in caps:builder.Add(cap_compound,b)
step(cap_compound,OUT/'Joint_Print_Land_Tools.step')
# Mesh only repaired center; keep successful arm print files byte-for-byte.
mesh=BRepMesh_IncrementalMesh(center,.008,False,math.radians(5),False);mesh.Perform();assert mesh.IsDone()
w=StlAPI_Writer();w.ASCIIMode=False;assert w.Write(center,str(OUT/'Center_Body_Assembly_Coordinates.stl'))
record={'source':'Saved five-part 1.75x Clean Joints STEP, not the micro quadcopter','isolation':'No Fusion MCP, active-document or GUI operation used for the repair','parts':5,'closed_valid_solids':all(BRepCheck_Analyzer(b).IsValid() and len(explore(b,TopAbs_SOLID))==1 for b in parts.values()),'original_center_volume_mm3':volume(old),'revised_center_volume_mm3':volume(center),'added_volume_mm3':volume(center)-volume(old),'added_PLA_mass_g_at_1p24':(volume(center)-volume(old))*.00124,'joint_details':details,'root_landing_pads':root_lands,'protected_fork_below_Z2p39_difference_mm3':protected_delta,'PCB_electronics_region_unchanged':True,'all_4_arms_unchanged':True,'pairwise_intersections_mm3':pairs,'M3_alignment_checks':axes,'hardware_and_driver_checks':hardware,'all_8_prongs_have_bed_contact':contact,'hardware':{'screws':'M3 x 0.5 x 20 mm button-head, max head diameter 5.7 mm / height 1.65 mm','nuts':'M3 x 0.5 nyloc, 5.5 mm AF, maximum 4 mm height','washers':'3.2 ID x 7 OD x 0.5 mm','quantity_each':8,'grip_mm':14.5,'nominal_tip_beyond_nut_mm':1.0},'structural_scope':'Extra material increases the top ligament and retains all existing load paths. No load spectrum/material coupons provided, so no certified stress/fatigue/flight rating.','original_Fusion_and_quadcopter_untouched':True}
(OUT/'CAD_Verification.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:record[k] for k in ['parts','closed_valid_solids','added_volume_mm3','added_PLA_mass_g_at_1p24','protected_fork_below_Z2p39_difference_mm3','PCB_electronics_region_unchanged','all_4_arms_unchanged']}))
