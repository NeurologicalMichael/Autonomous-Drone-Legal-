"""Register real STEP PCB/frame; create non-invasive ESC adapter and envelopes."""
import sys,json,math
from pathlib import Path
from OCP.STEPControl import STEPControl_Reader,STEPControl_Writer,STEPControl_AsIs
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.gp import gp_Pnt,gp_Trsf,gp_Vec
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Compound
from measure_frame import bbox,BRepGProp,GProp_GProps
ROOT=Path(__file__).absolute().parents[1];D=ROOT/'mechanical'
def read(name):
    r=STEPControl_Reader();assert int(r.ReadFile(str(D/name)))==1;r.TransferRoots();return r.OneShape()
def translate(s,x,y,z):
    t=gp_Trsf();t.SetTranslation(gp_Vec(x,y,z));return BRepBuilderAPI_Transform(s,t,True).Shape()
def box(x,y,z,dx,dy,dz):return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),dx,dy,dz).Shape()
def cylinder(x,y,z,r,h):return translate(BRepPrimAPI_MakeCylinder(r,h).Shape(),x,y,z)
def volume(s):
    p=GProp_GProps();BRepGProp.VolumeProperties_s(s,p);return p.Mass()
def export(s,name):
    w=STEPControl_Writer();w.Transfer(s,STEPControl_AsIs);w.Write(str(D/(name+'.step')))
def compound(shapes):
    c=TopoDS_Compound();builder=BRep_Builder();builder.MakeCompound(c)
    for s in shapes:builder.Add(c,s)
    return c
def main():
    frame=read('Drone_Modular_175x_Printable_Joints_MASTER.step');pcb=translate(read('Controller_RevB.step'),0,0,12)
    # The four original body mounting interfaces remain 35 x 38, Ø2.2.
    adapter=box(-22.5,-22,0,45,44,2)
    for x in (-17.5,17.5):
        for y in (-19,19):adapter=BRepAlgoAPI_Cut(adapter,cylinder(x,y,-1,1.1,4)).Shape()
    # Ø3.2 supports M3 hardware, or M2 with a suitable insulating/grommet adapter.
    # Conflicting EM40 revisions list M2 vs M3; measured received revision must decide.
    for x in (-10,10):
        for y in (-10,10):adapter=BRepAlgoAPI_Cut(adapter,cylinder(x,y,-1,1.6,4)).Shape()
    export(adapter,'ESC_20mm_Adapter_35x38')
    BRepMesh_IncrementalMesh(adapter,.05,False,.15,True).Perform();writer=StlAPI_Writer();writer.ASCIIMode=False;writer.Write(adapter,str(D/'ESC_20mm_Adapter_35x38.stl'))
    upper_adapter=translate(adapter,0,0,28.6)
    esc=box(-13.5,-14.5,33.6,27,29,7.6) # bounded volume, not a vendor CAD model
    battery=box(-16,34.5,7,32,61,31) # larger of RDQ's conflicting dimensions
    receiver=box(-55.5,-25,7,28,50,17) # exceeds FlySky current official 26.2 x 47 x 15
    gps=box(-6,-77.5,12,12,17,5)
    bodies={'populated_fc':pcb,'esc_adapter':upper_adapter,'esc_envelope':esc,'battery_envelope':battery,'receiver_envelope':receiver,'gps_envelope':gps}
    tests=[]
    for name,s in bodies.items():
        overlap=volume(BRepAlgoAPI_Common(frame,s).Shape());assert overlap<.001,(name,overlap)
        tests.append({'pair':['frame',name],'overlap_mm3':overlap})
    for i,(name,a) in enumerate(bodies.items()):
        for other,b in list(bodies.items())[i+1:]:
            overlap=volume(BRepAlgoAPI_Common(a,b).Shape());assert overlap<.001,(name,other,overlap)
            tests.append({'pair':[name,other],'overlap_mm3':overlap})
    spacers=[];bolts=[];fastener_results=[]
    for x in (-17.5,17.5):
        for y in (-19,19):
            lower=BRepAlgoAPI_Cut(cylinder(x,y,4,2,8),cylinder(x,y,3,1.1,10)).Shape()
            upper=BRepAlgoAPI_Cut(cylinder(x,y,13.6,2,15),cylinder(x,y,12.6,1.1,17)).Shape()
            shaft=cylinder(x,y,-5,1,40);head=cylinder(x,y,-7,1.9,2)
            # shaft/heads must not touch populated PCB. Nonthreaded geometric bound.
            overlap=volume(BRepAlgoAPI_Common(pcb,compound([shaft,head])).Shape());assert overlap<.001
            spacer_overlap=volume(BRepAlgoAPI_Common(pcb,compound([lower,upper])).Shape());assert spacer_overlap<.001
            spacers.extend([lower,upper]);bolts.extend([shaft,head])
            fastener_results.append({'xy':[x,y],'screw_to_populated_fc_overlap_mm3':overlap,'spacers_to_populated_fc_overlap_mm3':spacer_overlap})
    export(compound([frame,*bodies.values(),*spacers,*bolts]),'Drone_Integration_Envelope_Assembly')
    # Explicit side-entry cable clearance, above frame/under upper adapter.
    usb_access=box(-5,-54,13.5,10,31,8)
    for name,s in [('frame',frame),('esc_adapter',upper_adapter),('battery',battery),('esc',esc)]:
        overlap=volume(BRepAlgoAPI_Common(usb_access,s).Shape());assert overlap<.001
        tests.append({'pair':['USB side-entry cable envelope',name],'overlap_mm3':overlap})
    # Allocated upward-mating/side-bend corridors, not purchased cable models.
    # All terminate below the removable adapter; physical plug heights/bends
    # must fit these bounds rather than being silently assumed.
    corridors={'J3':box(-5,20,19,10,12,8),'J4':box(-26,-6,19,12,8,8),
      'J6':box(-24,7,19,14,8,8),'J8':box(14,-12,19,16,9,8),
      'J9':box(-15,-33,19,10,20,8),'J1_SWD':box(12,0,19,12,8,8)}
    for cname,cs in corridors.items():
      for name,s in [('frame',frame),*bodies.items()]:
        overlap=volume(BRepAlgoAPI_Common(cs,s).Shape());assert overlap<.001,(cname,name,overlap)
        tests.append({'pair':[cname+' allocated cable corridor',name],'overlap_mm3':overlap})
    result={'result':'PASS_FOR_STATED_CAD_ENVELOPES','pcb_mounting':[35,38,2.2],'nominal_pcb_mm':[43,47,1.6],
        'pcb_registered_origin':'Hole-centroid at CAD (0,0); PCB y reversed by STEP export. PCB underside z=12 mm; frame mounting face z=4 mm.',
        'frame_max_z_mm':4,'fc_underside_z_mm':12,'minimum_frame_to_board_gap_mm':8,
        'fc_populated_bbox_mm':bbox(pcb),'upper_adapter_underside_z_mm':28.6,
        'fc_component_to_adapter_clearance_mm':28.6-bbox(pcb)[5],
        'adapter_holes':{'frame':[35,38,2.2],'esc':[20,20,3.2]},'adapter_solid_mass_g_PLA1p26':volume(adapter)*.00126,
        'components':{name:bbox(s) for name,s in bodies.items()},'allocated_cable_corridors':{name:bbox(s) for name,s in corridors.items()},'collision_tests':tests,'fasteners':fastener_results,
        'limitations':['USB and SWD are explicitly conservative clearance envelopes. Other IC/connector models are pinned KiCad library representations.','Allocated cable corridors are constraints for choosing/placing actual mating plugs and bends, not vendor cable geometry.','ESC/battery/RX/GPS are bounded envelopes, not purchased measured parts. Actual revision, wires, connectors, threads, printed shrinkage and landing support require physical dry-fit.','Motor mount opposing distances independently measured as 9 mm; exact received motor pattern and safe screw penetration must be verified before purchase/assembly.','No stiffness/vibration/crash/thermal validation. Keep all five frame parts and their interfaces unchanged.']}
    (ROOT/'verification/populated_fit.json').write_text(json.dumps(result,indent=2)+'\n');print({k:result[k] for k in ('result','fc_populated_bbox_mm','fc_component_to_adapter_clearance_mm','adapter_solid_mass_g_PLA1p26')})
if __name__=='__main__':main()
