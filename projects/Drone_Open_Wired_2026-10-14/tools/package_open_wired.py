from pathlib import Path
import json,hashlib,zipfile,shutil
ROOT=Path(__file__).absolute().parents[1];downloads=Path('C:/Users/micha/Downloads')
audit=json.loads((ROOT/'verification/open_wired_audit.json').read_text())
export=json.loads((ROOT/'verification/export_validation.json').read_text())
viewer=json.loads((ROOT/'verification/viewer_QA.json').read_text())
blend=json.loads((ROOT/'verification/Blender_reopen_validation.json').read_text())
framing=json.loads((ROOT/'verification/exploded_framing.json').read_text());assert framing['all_component_corners_in_frame']
assert audit['all_STLs_watertight_single_component'] and audit['guard_absent']
assert not audit['wire_internal_interferences'] and not audit['prop_swept_disk_interferences'] and not audit['retention_print_interferences']
assert viewer['ready'] and not viewer['external_network_requests'] and not viewer['page_errors']
sources=json.loads((ROOT/'verification/baseline_inspection.json').read_text())['baseline_files_sha256']
for relative,expected in sources.items():assert hashlib.sha256((ROOT/'baseline'/relative).read_bytes()).hexdigest()==expected,relative
validation={'release':'OPEN WIRED 2026-10-14','scope':'Digital geometry and export checks; physical fit/thermal/RF/flight qualification remains outstanding',
 'original_baseline_hashes':'PASS','print_files':len(audit['mesh_checks']),'print_piece_count':13,'upper_guard':'REMOVED',
 'wire_routes':audit['wire_count'],'nominal_clearance_checks':'PASS with documented4mm endpoint exclusions and intentional diode connection',
 'STEP':export['STEP'],'GLB':export['GLB'],'Blender_reopen':blend,'viewer_local_QA':viewer,'exploded_render_framing':framing,
 'purchases_made':False,'published_online':False,'new_native_F3D_generated':False}
(ROOT/'PACKAGE_VALIDATION.json').write_text(json.dumps(validation,indent=2)+'\n')
data=json.loads((ROOT/'cad/assembly_components.json').read_text())
files={ROOT/'README.md',ROOT/'PACKAGE_VALIDATION.json'}
for folder in ['docs','print','presentation','viewer','licenses']:
 for p in (ROOT/folder).rglob('*'):
  if p.is_file() and p.suffix not in ['.blend1','.blend2']:files.add(p)
for name in ['Drone_Open_Wired_Colored.step','assembly_components.json','parametric_part_plan.json','display_parts.json','Electronics_Carrier.step','Camera_Rigid_Cradle.step','Camera_Edge_Retainer.step','Motor_Pilot_Clearance_Ring.step']:files.add(ROOT/'cad'/name)
for r in data['components']:files.add(ROOT/r['step']);files.add(ROOT/r['mesh'])
for r in json.loads((ROOT/'cad/display_parts.json').read_text()):files.add(ROOT/r['mesh'])
for name in ['Pololu_D24V5Fx.step','Pololu_D24V5Fx_dimensions.pdf','XIAO_ESP32S3_Sense_manufacturer.zip','OV5640_module_dimensions.pdf','Happymodel_EX1404.jpg','source_downloads.json','selected_source_downloads.json']:
 p=ROOT/'models'/name
 if p.exists():files.add(p)
for p in (ROOT/'models/XIAO_manufacturer').rglob('*.step'):files.add(p)
for name in ['Controller_RevB.step','Drone_Modular_175x_Printable_Joints_MASTER.step','Locked_Interfaces.json','ESC_20mm_Adapter_35x38.step','README_Print_Fix.md']:files.add(ROOT/'baseline/mechanical'/name)
for r in audit['mesh_checks']:
 if r['file'].startswith('KEEP_EXISTING_'):files.add(ROOT/'baseline/mechanical'/r['file'].removeprefix('KEEP_EXISTING_'))
for name in ['additional_parts_budget.csv','BOM_components.csv','connector_pin_truth.md','wiring.md']:files.add(ROOT/'baseline'/name)
toolnames=['cad_core.py','inspect_baseline.py','generate_printed_parts.py','prepare_open_revision.py','build_wiring.py','color_palette.py','export_colored_step.py','verify_open_wired.py','rebuild_geometry.py','render_open_wired.py','finish_presentation_views.py','build_viewer.py','build_documentation.py','slice_accessory_estimates.py','validate_exports.py','verify_blend.py','verify_viewer.cjs','package_open_wired.py','collect_purchase_evidence.py','setup_viewer_dependencies.py']
for name in toolnames:files.add(ROOT/'tools'/name)
files.add(ROOT/'tools/BUILD_NOTES.md')
for name in ['main.js','dependencies.json']:files.add(ROOT/'tools/viewer_build'/name)
for name in ['open_wired_audit.json','export_validation.json','viewer_QA.json','Blender_reopen_validation.json','exploded_framing.json','accessory_slice_mass.json','render_manifest.json','baseline_inspection.json','motor_interface_audit.json','budget_summary.json','viewer_isometric.png','viewer_exploded.png','print_purchase_sheet.png']:files.add(ROOT/'verification'/name)
files={p for p in files if p.is_file()}
manifest={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
(ROOT/'SHA256_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
out=downloads/'Drone_Open_Wired_2026-10-14.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for relative in manifest:z.write(ROOT/relative,relative)
 z.write(ROOT/'SHA256_MANIFEST.json','SHA256_MANIFEST.json')
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for relative,digest in manifest.items():assert hashlib.sha256(z.read(relative)).hexdigest()==digest,relative
printzip=downloads/'Drone_STLs_Open_2026-10-14.zip'
print_readme='''OPEN DRONE PRINT SET —14October2026

10uniqueSTLs /13printedpieces for the full assembly. Units:millimeters.
Files already have print orientation and Z=0 grounding; use100%scale.

KEEP EXISTING if already correctly printed:
1×Center_Body_175x_Print_Fix
1×each Front_Left,Front_Right,Rear_Left,Rear_Right175xarm
1×ESC_20mm_Adapter_35x38

NEW accessory set (7pieces):
1×Electronics_Carrier — open revision; reprint only if you printed old guarded carrier
1×Camera_Rigid_Cradle
1×Camera_Edge_Retainer
4×Motor_Pilot_Clearance_Ring (oneSTL, print4copies)

Upper canopy/guard:REMOVED. No print or screws needed for it.

New PETG accessories:0.4mm nozzle,0.2mm layers,4walls,6top/bottom layers,
15%gyroid, rings100%rectilinear. Approx23.66g set, supports off, based on
PrusaSlicer2.8.1. Actual printed mass unknown. Camera cradle may need local
support beneath small ledges; inspect preview. Carrier has7mmGPS bridges and
3.5mmreceiver-channel bridges. Use supplied orientations and inspect holes.
Existing frame keeps its original PLA settings/local joint modifiers.
Largest existing center208mm long; allow220×220mm bed and sensible brim.

All10STLs pass watertight, consistent winding and single connected component.
Incoming camera/BEC/ESC/battery revisions, actual fastener insertion and print
tolerances still require physical verification. Do not print propellers,
motors, wire meshes or electronics. The custom PCB remains unbuilt.
See full package print/purchase sheet and wiring notes before assembly.
'''
with zipfile.ZipFile(printzip,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for r in audit['mesh_checks']:z.write(ROOT/'print'/r['file'],r['file'])
 z.write(ROOT/'docs/PRINT_LIST.csv','PRINT_LIST.csv');z.writestr('READ_ME_FIRST.txt',print_readme)
with zipfile.ZipFile(printzip) as z:assert z.testzip() is None
result={'full_package':{'path':str(out),'bytes':out.stat().st_size,'files':len(manifest)+1,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'CRC_and_file_SHA256':'PASS'},
 'print_package':{'path':str(printzip),'bytes':printzip.stat().st_size,'STL_count':10,'sha256':hashlib.sha256(printzip.read_bytes()).hexdigest(),'CRC':'PASS'}}
(ROOT/'verification/package_checks.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2),flush=True)
