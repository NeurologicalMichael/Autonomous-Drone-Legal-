"""Model packaging and manufacturing exports. Never submit an order."""
from pathlib import Path
import subprocess,json
from sexpr import *
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
ROOT=Path(__file__).absolute().parents[1];D=ROOT/'hardware/revision_B_working';NAME='Finished Autonomous Drone PCB'
old='Connector_USB.3dshapes/USB_Micro-B_Amphenol_10103594-0001LF_Horizontal.step'
new='Connector_USB.3dshapes/USB_CLEARANCE_ENVELOPE_NOT_VENDOR_MODEL.step'
dest=ROOT/'mechanical/models'/new;dest.parent.mkdir(parents=True,exist_ok=True)
# Deliberately oversized 9 x 8 x 4.5 mm clearance envelope; no exact connector CAD available.
w=STEPControl_Writer();w.Transfer(BRepPrimAPI_MakeBox(gp_Pnt(-4.5,-4,0),9,8,4.5).Shape(),STEPControl_AsIs);w.Write(str(dest))
# Manufacturer-drawing bounds, not a detailed vendor model: contacts/body/tolerance
# fit within 6.5 x 6.85 x 5.2 mm. Used only for conservative clearance checks.
header=ROOT/'mechanical/models/Connector_PinHeader_1.27mm.3dshapes/Harwin_M50_3600542_CLEARANCE_ENVELOPE.step'
header.parent.mkdir(parents=True,exist_ok=True)
w=STEPControl_Writer();w.Transfer(BRepPrimAPI_MakeBox(gp_Pnt(-3.25,-3.425,0),6.5,6.85,5.2).Shape(),STEPControl_AsIs);w.Write(str(header))
for f in [D/(NAME+'.kicad_pcb'),*list((D/'Drone_RevB.pretty').glob('*.kicad_mod'))]:
    s=f.read_text().replace(old,new).replace('${KICAD10_3DMODEL_DIR}','${KIPRJMOD}/../../mechanical/models');f.write_text(s)
cli=r'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe';pcb=str(D/(NAME+'.kicad_pcb'));sch=str(D/(NAME+'.kicad_sch'))
M=ROOT/'manufacturing';M.mkdir(exist_ok=True)
commands=[['sch','export','netlist','--format','kicadxml','-o',str(ROOT/'verification/final_netlist.xml'),sch],
 ['sch','erc','--format','json','-o',str(ROOT/'verification/final_erc.json'),sch],
 ['pcb','drc','--schematic-parity','--format','json','-o',str(ROOT/'verification/final_drc.json'),pcb],
 ['pcb','export','gerbers','--layers','F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts','-o',str(M/'gerbers')+'/',pcb],
 ['pcb','export','drill','--format','excellon','--excellon-units','mm','--excellon-separate-th','--generate-map','--generate-report','--report-path',str(M/'drills/drill_report.txt'),'--map-format','svg','-o',str(M/'drills')+'/',pcb],
 ['pcb','export','pos','--format','csv','--units','mm','--side','front','--smd-only','-o',str(M/'pick_and_place.csv'),pcb],
 ['pcb','export','svg','--layers','F.Fab,F.SilkS,Edge.Cuts','--sketch-pads-on-fab-layers','--page-size-mode','2','--mode-single','--exclude-drawing-sheet','-o',str(M/'assembly.svg'),pcb],
 ['pcb','export','step','--force','--subst-models','--user-origin','127.5x101mm','-o',str(ROOT/'mechanical/Controller_RevB.step'),pcb]]
results=[]
for command in commands:
    p=subprocess.run([cli,*command],capture_output=True,text=True);results.append({'args':command,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
    print(command[:3],p.returncode,flush=True)
(ROOT/'verification/manufacturing_exports.json').write_text(json.dumps(results,indent=2)+'\n')
assert all(r['exit']==0 for r in results),results
