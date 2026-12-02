"""Read-only final artifact consistency checks; never changes electrical design."""
from pathlib import Path
import csv,json,math,hashlib,collections,xml.etree.ElementTree as ET
from sexpr import parse,children,one,properties
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clean(s):return s.lstrip('/')
def main():
 d=ROOT/'hardware/revision_B_working';pcb=d/'Finished Autonomous Drone PCB.kicad_pcb';sch=d/'Finished Autonomous Drone PCB.kicad_sch'
 t=parse(pcb.read_text());segs=children(t,'segment');vias=children(t,'via');fps=children(t,'footprint')
 erc=json.loads((ROOT/'verification/final_erc.json').read_text());drc=json.loads((ROOT/'verification/final_drc.json').read_text())
 assert not erc['ignored_checks'] and not drc['ignored_checks']
 assert not any(s['violations'] for s in erc['sheets'])
 assert not any(drc[k] for k in ['violations','unconnected_items','schematic_parity'])
 pr=json.loads((d/'Finished Autonomous Drone PCB.kicad_pro').read_text());assert not pr['board']['design_settings'].get('drc_exclusions',[])
 xml=ET.parse(ROOT/'verification/final_netlist.xml');pins={}
 for net in xml.findall('./nets/net'):
  for n in net.findall('node'):pins[(n.attrib['ref'],n.attrib['pin'])]=clean(net.attrib['name'])
 intended=json.loads((ROOT/'verification/intended_connections.json').read_text());count=0
 for ref,pmap in intended.items():
  for pin,net in pmap.items():
   if net is not None:assert pins.get((ref,pin))==net,(ref,pin,net,pins.get((ref,pin)));count+=1
 assert pins['U5','6']=='3V3' and pins['U5','8']=='3V3' and pins['U5','7']=='GND'
 assert pins['U3','1']=='5V_IN' and pins['U3','5']=='3V3'
 assert pins['U6','2']=='USB_VBUS' and pins['U6','4']=='USB_DETECT'
 # USB VBUS is a distinct source/detect net; it cannot be used as FC 5 V power.
 assert pins['J7','1']!=pins['J5','1']
 trace={}
 for net in ['USB_DM_CONN','USB_DP_CONN','USB_DM_ESD','USB_DP_ESD','USB_DM_MCU','USB_DP_MCU','HSE_IN','HSE_OUT']:
  ss=[s for s in segs if clean(one(s,'net')[1])==net]
  vv=[v for v in vias if clean(one(v,'net')[1])==net]
  lengths=[math.dist(list(map(float,one(s,'start')[1:])),list(map(float,one(s,'end')[1:]))) for s in ss]
  assert ss and not vv and all(one(s,'layer')[1]=='F.Cu' for s in ss),net
  trace[net]={'length_mm':round(sum(lengths),6),'segment_count':len(ss),'via_count':len(vv),'layers':sorted(set(one(s,'layer')[1] for s in ss))}
 trace['USB_DM_total_mm']=round(sum(trace[k]['length_mm'] for k in ['USB_DM_CONN','USB_DM_ESD','USB_DM_MCU']),6)
 trace['USB_DP_total_mm']=round(sum(trace[k]['length_mm'] for k in ['USB_DP_CONN','USB_DP_ESD','USB_DP_MCU']),6)
 trace['USB_length_difference_mm']=round(abs(trace['USB_DM_total_mm']-trace['USB_DP_total_mm']),6)
 assert not any(one(s,'layer')[1]=='In1.Cu' for s in segs)
 assert all(list(one(v,'layers')[1:])==['F.Cu','B.Cu'] for v in vias)
 bom=list(csv.DictReader((ROOT/'manufacturing/BOM_components.csv').open(encoding='utf8')))
 pos=list(csv.DictReader((ROOT/'manufacturing/pick_and_place.csv').open(encoding='utf8')))
 assert len(bom)==len(pos)==47
 assert {r['Designator'] for r in bom}=={r['Ref'] for r in pos}
 assert all(r['MPN'] and r['Manufacturer'] for r in bom)
 assert all(r['Side']=='top' for r in pos)
 footprint_refs={properties(fp)['Reference'] for fp in fps};assert footprint_refs=={r['Ref'] for r in pos}|{'H1','H2','H3','H4'}
 for ref in ['H1','H2','H3','H4']:
  fp=next(fp for fp in fps if properties(fp)['Reference']==ref);pad=one(fp,'pad');assert pad[2]=='np_thru_hole' and float(one(pad,'drill')[1])==2.2
 report={'result':'PASS','source_sha256':{'schematic':sha(sch),'pcb':sha(pcb)},'erc_violations':0,'erc_ignored_checks':[], 'drc_violations':0,'drc_unconnected':0,'drc_parity_errors':0,'drc_ignored_checks':[],'connected_pins_checked':count,'components':47,'mounting_holes':4,'bom_pick_place_reference_match':True,'vias':len(vias),'through_vias_only':True,'In1_signal_tracks':0,'tracks_per_layer':dict(collections.Counter(one(s,'layer')[1] for s in segs)),'critical_routing':trace,'USB_impedance':'Nominal 0.18 mm width/0.10 mm gap above 0.10 mm FR4 reference. Vendor stack/90-ohm tolerance approval and physical USB validation remain required. Fanouts are wider.','manufacturing_geometry':'Edge.Cuts centerline 43 x 47 mm; Gerber job bounding box 43.05 x 47.05 includes the 0.05 mm outline stroke. Nominal thickness 1.6 mm.'}
 report['USB_nominal_coupled_model_ohms']=86.367
 report['USB_model_limit']='Unmodified KiCad 10.0 coupled-microstrip calculation, bare conductors; soldermask/pads/actual vendor stack not modeled. See usb_impedance.json.'
 (ROOT/'verification/release_audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
 # Readable pin truth comes directly from the final schematic netlist.
 out=['# Final connector pin truth','', 'Pin numbers refer to KiCad pad numbers. Match the pin-1 mark and continuity-test every completed harness; viewing a mating plug reverses the apparent order. Never rely on wire colors.','', '| Connector | Pin | Final net |','|---|---:|---|']
 for ref in ['J1','J3','J4','J5','J6','J7','J8','J9']:
  rows=sorted([(p,n) for (r,p),n in pins.items() if r==ref],key=lambda item:(not item[0].isdigit(),int(item[0]) if item[0].isdigit() else item[0]))
  for p,n in rows:out.append(f'| {ref} | {p} | {n} |')
 (ROOT/'docs/connector_pin_truth.md').write_text('\n'.join(out)+'\n')
if __name__=='__main__':main()
