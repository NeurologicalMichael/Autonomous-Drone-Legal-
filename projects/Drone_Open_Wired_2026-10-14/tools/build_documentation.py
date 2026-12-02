from pathlib import Path
import json,csv,shutil,html,math
ROOT=Path(__file__).absolute().parents[1];D=ROOT/'docs';D.mkdir(exist_ok=True)
prior=Path('C:/Users/micha/Downloads/Drone_Completion_RevB_2026-10-08')
for name in ['BOM_components.csv','BOM_grouped.csv','pick_and_place.csv']:
 shutil.copy2(prior/'manufacturing'/name,D/('FC_RevB_'+name))
for name in ['connector_pin_truth.md','wiring.md']:
 shutil.copy2(ROOT/'baseline'/name,D/name)
shutil.copytree(prior/'licenses',ROOT/'licenses/KiCad',dirs_exist_ok=True)
data=json.loads((ROOT/'cad/assembly_components.json').read_text());audit=json.loads((ROOT/'verification/open_wired_audit.json').read_text())
plan=json.loads((ROOT/'cad/parametric_part_plan.json').read_text());masses={p['id']:p['solid_mass_g_PETG_1p27'] for p in plan['parts']}
added=masses['Electronics_Carrier']+masses['Camera_Rigid_Cradle']+masses['Camera_Edge_Retainer']+4*masses['Motor_Pilot_Clearance_Ring']
slice_file=ROOT/'verification/accessory_slice_mass.json'
slice_data=json.loads(slice_file.read_text()) if slice_file.exists() else None
prints=[]
for r in audit['mesh_checks']:
 file=r['file'];qty=4 if 'Motor_Pilot_Clearance_Ring' in file else 1
 status='KEEP EXISTING if already printed correctly' if file.startswith('KEEP') else 'NEW PRINT'
 if 'Electronics_Carrier' in file:status='NEW PRINT / REPRINT only if you printed the previous guarded carrier'
 if 'Center_Body' in file:status='KEEP corrected Print_Fix body; reprint only an older failed body'
 note='Supplied orientation; 100% scale.'
 if 'Center_Body' in file:note+=' Electronics deck down; all eight fork landing faces must touch the bed.'
 if 'Electronics_Carrier' in file:note+=' Base down; inspect the seven-mm GPS bridges and underside receiver tie channels.'
 if 'Cradle' in file:note+=' Base down. Check the two small front ledges; use local support if needed.'
 if 'Retainer' in file:note+=' Already flipped for printing; top bridge down.'
 if 'Ring' in file:note+=' Flat; 100% infill. Confirm pilot and screw depth on actual motor.'
 prints.append({'file':file,'quantity':qty,'label':status,'size_mm':' × '.join(f'{v:.2f}' for v in r['dimensions_mm']),'notes':note,'watertight':r['watertight'],'connected_components':r['connected_components']})
with (D/'PRINT_LIST.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=prints[0].keys());w.writeheader();w.writerows(prints)
budget=[]
def part(item,quantity,line,url,status='Observed price 2026-10-14',fit=''):
 budget.append({'Item':item,'Quantity':quantity,'Line_USD':line,'Price_status':status,'Purchase_URL':url,'Receiving_check':fit,'Ownership':'Purchase unless ownership independently confirmed'})
base=list(csv.DictReader((ROOT/'baseline/additional_parts_budget.csv').open()))
names=[('4 × Happymodel EX1404, 2750KV ONLY',1,'Four motors; 4S, 1.5mm shaft, 9mm opposing M2 holes. Four printed pilot rings required.'),
 ('JHEMCU EM40A 4-in-1 ESC',1,'2–6S, 20x20 mounting; verify received M3 revision, pad order, supplied capacitor and actual height.'),
 ('Gemfan 4024, 1.5mm center, pack of 8',1,'4 CW + 4 CCW; install 2 each. Confirm T-mount holes and actual 5.5mm hub before choosing prop screws.'),
 ('Flywoo GM10 Nano V3 GPS WITH COMPASS',1,'12x17x5mm; actual six-wire labels, supply and I2C voltage/orientation must be checked.'),
 ('FlySky FS-i6 transmitter + FS-iA6B receiver',1,'AFHDS 2A. Existing GT2B/AFHDS 3-channel radio is insufficient. Verify servo iBUS output.'),
 ('RDQ 4S 850mAh 75C XT60 battery',1,'Select XT60, not XT30. Received pack, cable exit and balance lead dimensions must be measured.'),
 ('Pololu D24V5F5 flight 5V/500mA supply',1,'Dedicated to FC, GPS and receiver. Do not add camera load.'),
 ('ToolkitRC M4AC XT60 AC balance charger',1,'4S-compatible; confirm AC cord supplied/local mains. Balance connector must match the actual battery.')]
for b,(name,q,fit) in zip(base[:8],names):part(name,q,float(b['Line_USD']),b['Purchase_URL'],fit=fit)
part('Seeed XIAO ESP32-S3 Sense, SKU113991115',1,13.99,'https://www.seeedstudio.com/XIAO-ESP32S3-Sense-p-5639.html',fit='Choose Sense WITH camera. Current OV5640/OV3660 module, flex, heat sink and antenna differ from the legacy vendor STEP; receiving check required.')
part('RUSH Micro BEC 6–30V to 5V/2A',1,3.99,'https://rushfpv.net/products/5v2a-step-down-module',fit='Camera-only rail. Allocated 16x18x5mm model is not a manufacturer dimension claim; measure the board before mounting.')
core=round(sum(r['Line_USD'] for r in budget),2)
allowances=[('47 RevB board components, including minimum-order extras',45,'FC_RevB_BOM_components.csv'),('4-layer bare PCB batch',15,'Corrected 2026-10-08 RevB manufacturing package; obtain quote'),('Stencil / PCB assembly service',60,'Obtain quote; do not double-count components if PCBA quote includes them'),('All retention, harnesses, wire, diode, foam and consumables below',65,'Aggregate allowance; hardware rows below are quantities, not extra costs'),('Filament consumed',4,'Existing spool availability unconfirmed; a new full spool costs more'),('Combined shipping',50,'Multi-vendor allowance, not a checkout quote'),('Sales tax / tariffs reserve',45,'Allowance; actual destination and checkout determine tax')]
for name,amount,note in allowances:part(name,1,amount,'','UNQUOTED planning allowance',note)
total=round(sum(r['Line_USD'] for r in budget),2)
with (D/'PURCHASE_LIST_AND_BUDGET.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=budget[0].keys());w.writeheader();w.writerows(budget)
hardware=[
 ('Frame joints','8','M3×20 button-head; head Ø5.7×1.65mm','Reuse matching existing hardware if present; original grip14.5mm + washer0.5 + nyloc4 leaves1mm tip.'),
 ('Frame joint nuts','8','M3 nyloc, AF5.5mm ×4mm high','Original frame interface; do not replace with oversized nuts.'),
 ('Frame joint washers','8','ID3.2 × OD7 ×0.5mm','Fits original head side.'),
 ('FC stack bolts','4','M2×40 socket-head; head Ø3.8×2mm','Through actual 35×38mm pattern. No drilling the PCB.'),
 ('FC upper / camera foot nuts','6','M2 hex, AF4 ×1.6mm high','4 stack +2 camera foot.'),
 ('FC upper / camera foot washers','6','ID2.2 × OD5 ×0.3mm','4 stack +2 camera foot.'),
 ('FC lower insulating spacers','4','6mm long; OD4 / ID2.2mm','Changed from the old bare-frame stack because the carrier adds2mm.'),
 ('FC upper insulating spacers','4','15mm long; OD4 / ID2.2mm','Preserves connector height below the existing ESC adapter.'),
 ('ESC screws','4','M3×10 button-head; head Ø5.7×1.65mm','Conditional on received M3-hole EM40A revision.'),
 ('ESC insulating spacers','4','3mm long; OD5 / ID3.2mm','Actual component/copper keepouts must be checked on the received ESC.'),
 ('ESC washers / nuts','4 each','ID3.2 × OD7 ×0.5mm washers; M3 AF5.5×2.4mm nuts','Washer-to-component clearance is unverified on actual commercial ESC layout.'),
 ('Motor screws','16','M2×10 socket-head; head Ø3.8×2mm','5mm frame +3mm printed ring +0.5mm washer → nominal1.5mm insertion. Measure maximum safe motor thread depth.'),
 ('Motor screw washers','16','ID2.2 × OD5 ×0.5mm','Do not omit without recalculating insertion depth.'),
 ('Prop screws — conditional','8','M2×7; low head Ø≤3.8mm, height≤1.5mm','Only after actual prop hub and motor top-thread depth check. Nominal1.5mm thread with 5.5mm hub. Supplied compatible screws preferred. Socket-head2mm versions require updating the head envelope.'),
 ('Camera foot screws','2','M2×8 socket-head; head Ø3.8×2mm','Mount x±12,y110mm in new plastic only; nut below carrier outside original frame.'),
 ('Battery retention','2 cut pieces','9.5–10mm wide ×250mm long self-gripping hook-and-loop','Approximately200mm path plus≥30mm overlap. Wrap outside deck per model; old10mm tray slots are not used for this outer route. Physical pull test required.'),
 ('Nylon ties, short','22 fitted; buy25+','2.5×100mm, band thickness≤0.8mm','8 arm bundles,2 camera retainer,4 power-board retention,4 harness strain relief,2 antenna support,2 capacitor/branch retention. Locations beyond the modeled12 ties require choosing on actual components clear of hot parts.'),
 ('Nylon ties, receiver','2 fitted; buy5+','2.5×150mm, band thickness≤0.8mm','Use underside channels at y±16mm; bottom band above original deck. Do not pull through solid frame.'),
 ('Battery anti-slip foam','2','5×60×3mm closed-cell foam strips','Under battery; compression and pack fit require physical check.'),
 ('GPS foam','1','12×17×0.5mm adhesive pad','Full underside on GPS shelf; antenna exposed. Verify adhesion and vibration retention.'),
 ('Receiver / buck foam','1 small sheet','1mm insulating adhesive foam, cut around component keepouts','Keep barometer vent, buck hot surfaces and pads uncovered.'),
 ('Motor phase extensions','4m total','20AWG stranded silicone, black; approximately Ø1.8mm allocation','12 leads; cut each on actual frame with service allowance. Confirm supplied motor lead gauge and solder-joint strain relief.'),
 ('Main battery leads','0.5m red +0.5m black','16AWG stranded silicone; approximately Ø3mm','Reuse supplied ESC pigtail if suitable. Keep power branches insulated.'),
 ('Power branch leads','0.5m red +0.5m black','22AWG stranded silicone','Dedicated flight buck and camera buck inputs, never raw4S to a5V pad.'),
 ('Camera5V leads','0.5m red +0.5m black','26AWG stranded flexible wire','SS14 inline on positive camera5V feed; common ground.'),
 ('Signal / FC5V leads','3m total assorted colors','28AWG stranded wire compatible with GH crimp contacts','Model is a routing guide; measure harnesses and continuity-test every pin.'),
 ('FC GH pigtails — preferred','1×5-pin,3×4-pin,1×3-pin','JST GH1.25mm precrimped tails, verified mating type','J3, J4, J8, J9, J6. J8 uses3 contacts; J9 uses2. Commercial module ends are verified separately.'),
 ('GH alternative — do not buy both methods','1×GHR-05V-S,3×GHR-04V-S,1×GHR-03V-S +25contacts','SSHL-002T-P0.2 contacts; 26–30AWG per JST data','Use genuine matching crimp tooling or precrimp leads. Optional bench J5: GHR-02V-S +2contacts.'),
 ('Receiver mating socket','1','0.1in /2.54mm 3-position servo socket','Connect actual iBUS servo output, not iBUS SENS.'),
 ('Aircraft XT60 connector','1','Genuine AMASS XT60 with exposed male contacts to mate protected battery socket','Confirm battery/ESC supplied connectors first; do not buy duplicate pigtails unnecessarily.'),
 ('Camera isolation diode','1 fitted; buy2+','SS14-13-F or equivalent1A/40V Schottky, SMA','Anode from camera BEC5V, cathode stripe to XIAO5V. Verify forward drop and peak load; no raw battery feed to this diode/camera.'),
 ('ESC capacitor','1','Use correctly rated supplied ESC capacitor','Included with selected ESC listing. Value/rating/size must be read on supplied part; do not infer from allocation model. Replace only if rating inadequate.'),
 ('Insulation / strain relief','1 small kit','Heat-shrink2,3,6mm; silicone sleeving; small adhesive tie anchors; solder/flux','Insulate diode and branches; retain receiver antennas with nonconductive supports. Keep free from prop disks and camera view.'),
 ('USB / SWD service access','As needed','Micro-USB data cable for FC; USB-C data cable for XIAO;1.27mm10pin SWD adapter/leads','Existing Tiny2040 is a reported-owned candidate debug probe only after compatible firmware/interface validation.'),
 ('Transmitter AA cells','4, if not supplied/owned','Match FS-i6 manufacturer battery requirements','Not part of airborne model; verify rechargeable cell policy/voltage in transmitter manual.')]
with (D/'RETENTION_AND_HARNESSES.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['Item','Quantity','Specification','Fit / purchasing condition']);w.writerows(hardware)
def table(headers,rows):
 return '<table><thead><tr>'+''.join('<th>'+html.escape(h)+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table>'
printrows=[[f'<a href="../print/{r["file"]}">{html.escape(r["file"])}</a>',r['quantity'],html.escape(r['label']),r['size_mm'],html.escape(r['notes'])] for r in prints]
buyrows=[[html.escape(r['Item']),r['Quantity'],f'${r["Line_USD"]:.2f}',html.escape(r['Price_status']),f'<a href="{html.escape(r["Purchase_URL"])}">Product page ↗</a>' if r['Purchase_URL'] else html.escape(r['Receiving_check'])] for r in budget]
style='''body{font:15px system-ui,sans-serif;color:#21313a;max-width:1200px;margin:40px auto;padding:0 25px;background:#f7f9fa}h1{font-size:30px}h2{margin-top:42px}p{line-height:1.6}a{color:#196477}table{border-collapse:collapse;width:100%;font-size:12px;background:white}td,th{padding:11px;text-align:left;vertical-align:top;border:1px solid #dce3e7}th{background:#e9eff2}td:first-child{max-width:370px;overflow-wrap:anywhere}.summary{background:#183541;color:white;padding:24px;border-radius:9px}.summary b{font-size:24px}.warn{padding:14px 18px;background:#fff2d8;border-left:4px solid #b68c32}.downloads{display:flex;gap:16px;flex-wrap:wrap}.gallery{display:grid;grid-template-columns:1fr 1fr;gap:15px}.gallery img{width:100%}small{color:#627783}@media print{body{background:white;margin:0;max-width:none;font-size:10px}.gallery{display:none}td,th{padding:5px;font-size:9px}}'''
page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Drone print and purchase list — open wired</title><style>'+style+'</style><h1>Drone — open, wired assembly</h1><p>14 October2026 · Upper guard removed · Original frame and motor centers preserved · No purchases made</p><div class="downloads"><a href="../viewer/index.html">Interactive3D viewer</a><a href="../cad/Drone_Open_Wired_Colored.step">Colored STEP</a><a href="../presentation/Drone_Open_Wired.blend">Editable Blender</a><a href="PRINT_LIST.csv">Print CSV</a><a href="PURCHASE_LIST_AND_BUDGET.csv">Budget CSV</a><a href="RETENTION_AND_HARNESSES.csv">Hardware CSV</a></div><p class="warn">These are completed mesh/STEP/presentation exports, with nominal CAD checks. Incoming commercial part dimensions, fastener insertion, printed fit, thermal/RF behavior and flight testing remain unverified. Wire colors never establish plug pin order.</p><h2>Print list</h2><p>10 unique STLs /13 printed pieces for the complete assembly. If the corrected frame and ESC adapter are already printed, keep them: only7 accessory pieces are new. Do not print motors, propellers, electronics or wire meshes. The canopy is removed and is not in this list.</p>'+table(['STL file','Qty','Action','Size in mm','Printing / fit'],printrows)+f'<p>New accessories total <b>{added:.2f}g solid PETG</b> at1.27g/cm³. Infill/slicing changes actual mass. The earlier five-part frame estimate was118.79g PLA; actual printed weight is unknown.</p><p>Default new-accessory settings:0.4mm nozzle,0.2mm layers,4 walls,6 top/bottom layers,15%gyroid PETG. Motor rings:100%infill. Use the supplied orientations at100%scale. Carrier GPS webs bridge7mm: inspect the slicer preview and tune bridge cooling. Camera cradle: local support beneath small ledges if your printer needs it. Keep support out of slots and mating holes. Existing frame retains its earlier PLA settings and solid/local wall modifiers at joints.</p><h2>Parts to purchase</h2><div class="summary">Selected modules +charger: <b>${core:.2f}</b><br>Complete planning estimate: <b>${total:.2f}</b> versus$100 budget<br>Includes unquoted board fabrication/assembly, accessories, filament, shipping and tax allowances. Actual spending:$0.</div><p>Core prices checked14October2026; GPS price confirmed on its official product page. Stock and variant must be checked again before ordering. Nothing below is assumed owned. PCB assembly is not an already-purchased part.</p>'+table(['Part / allowance','Qty','Line USD','Price basis','Link / allowance detail'],buyrows)+'<h2>Exact retention and harness quantities</h2><p>These quantities are included in the$65 aggregate accessories allowance above; do not add that allowance a second time. An exact supplier cart is still required. Buying minimum packs can exceed the allowance.</p>'+table(['Item','Qty','Specification','Fit / purchasing condition'],[[html.escape(str(c)) for c in r] for r in hardware])+'<h2>Supplier references for generic items</h2><p><a href="https://www.mcmaster.com/products/screws/">Standard fasteners — choose the exact dimensions above</a> · <a href="https://www.wirecare.com/products/vrw0-38bk-velcro-brand-one-wrap-tape-25-yd-roll-3-8-black">Verified compatible3/8in ONE-WRAP roll example</a> (9.525mm wide; cut2×250mm; a full25yd roll is excessive for this project, seek a small cut length) · <a href="https://www.digikey.com/en/products/detail/jst-sales-america-inc/GHR-05V-S/807817">JST GH housing example</a> · <a href="https://www.getfpv.com/accessories-390/wire.html">Silicone wire category</a>. These catalog references are not priced exact carts.</p><h2>Custom flight controller</h2><p>The corrected RevB custom PCB does not physically exist yet. The component-level purchase list is <a href="FC_RevB_BOM_components.csv">47-reference exact-MPN BOM</a>; quantities are grouped in <a href="FC_RevB_BOM_grouped.csv">grouped BOM</a>, with <a href="FC_RevB_pick_and_place.csv">pick-and-place</a>. Use the corrected8OctoberRevB release for Gerbers and electrical review, not historical unsafe board sources. Fabrication, assembly and successful bring-up remain required.</p><h2>Reported owned / reuse</h2><p>User-reported: FS-GT2B3-channel transmitter, FS-GR3E and Das87AFHDS receivers, DasMikro1S3A brushed ESC,1S LiPo, brushed motor, steering hardware, LEDs, wires/connectors and Tiny2040. None has been physically inspected. The car radio and brushed powertrain are not the selected flight system. Reuse only verified suitable wire/connectors and, if configured/tested, Tiny2040 as a debug probe. Keep any already-correct printed frame/adapter.</p><h2>Assembly and remaining measurements</h2><ol><li>Dry-fit the corrected five-part frame. Original motor centers, keyed joints and9mm opposing motor-hole pattern remain unchanged.</li><li>Fit the open carrier with4×6mm lower FC spacers, FC,4×15mm upper spacers and the existing ESC adapter. Use the actual35×38mmM2 pattern. No upper guard or guard screws are needed.</li><li>Fit the ESC with3mm insulating spacers and the hardware for its actual hole revision. Inspect washer/copper/component keepouts.</li><li>Attach receiver using the two underside tie channels, above the original frame deck. Fit GPS and power boards with insulating foam and ties that avoid hot components and antenna faces.</li><li>Fit the camera cradle using2×M2×8, and its edge retainer using two2.5mm ties. Check the received camera revision, heat sink/flex, USB plug and field of view before printing/adjusting the cradle. No invented camera PCB holes.</li><li>Fit4×3mm motor rings and motor screws with0.5mm washers. Confirm rear pilot clearance and maximum safe thread insertion before tightening. Leave props off.</li><li>Route the three phase leads along each arm and secure twice per arm. Route battery leads and buck branches as shown; keep main current out of FC connectors. Loop battery straps outside the original deck; never force straps through a solid region.</li><li>Use the <a href="wiring.md">RevB wiring instructions</a> and <a href="connector_pin_truth.md">netlist-derived FC pin map</a>. Add the separate camera BEC and SS14 feed described in <a href="WIRING_NOTES.md">camera/wire notes</a>. Check connector views and continuity; do not follow illustrative color order.</li><li>Verify insulation, polarity, regulated voltages, no-prop motor numbering/direction, command-link failsafes, battery retention and full stick/arming behavior. Weigh the complete aircraft. Check camera/RC2.4GHz coexistence, GPS reception, thermal rise and vibration before any flight testing.</li></ol><p>Need access to a multimeter, current-limited bench supply or suitable smoke limiter, soldering/crimp tools and a verified SWD probe/adapter. Tool ownership is not confirmed and tool purchases are excluded from the estimate. A smoke limiter is a bench tool, never carried in flight.</p><h2>Views</h2><div class="gallery">'+''.join(f'<a href="../presentation/{name}"><img src="../presentation/{name}" alt="{name}"></a>' for name in ['01_Open_Wired_Isometric.png','02_Top.png','03_Front.png','04_Right.png','05_Bottom.png','06_Electronics_Detail.png','07_Exploded_Uncropped.png'])+'</div></html>'
(D/'PRINT_AND_PURCHASE_LIST.html').write_text(page,encoding='utf-8')
if slice_data:
 page=page.replace('Infill/slicing changes actual mass.',f'PrusaSlicer estimates {slice_data["set_mass_g"]:.2f} g for this set at the documented settings (supports off). Actual mass is still unmeasured.')
 (D/'PRINT_AND_PURCHASE_LIST.html').write_text(page,encoding='utf-8')
(D/'WIRING_NOTES.md').write_text('''# Open wired revision — connections and limits

The CAD contains44 routed leads, including12motor phases, battery/ESC power,
dedicated flight/camera buck branches, FC–ESC signal harness, receiver iBUS,
GPS UART/compass and representative antenna leads. `wire_routes.json` records
each centerline, diameter, length, bend radius and logical connection.

Red means intended positive supply; black means ground or motor phase. Other
colors distinguish signals. These colors are not any commercial harness order.
FC connector identities and pins come from corrected RevB netlist. Match pad1,
view the correct mating side, verify commercial pad labels and continuity-test.
Endpoints on unreceived commercial units are allocated routing regions.

Camera:4S battery branches to separate RUSH6–30V→5V/2A BEC. Its5V output goes
to the anode of a1A/40V SS14 diode; cathode stripe goes to XIAO5V pad. Ground
is common. Do not put raw4S on XIAO5V/BAT pads. Do not load the flight500mA
Pololu buck with camera current. Seeed external5V diode guidance:
https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/

The XIAO is a combined camera/MCU, not a Linux computer. It supports capture,
WiFi streaming and small embedded inference. It has no invented FC command
protocol or navigation data link in this mechanical model. GPS missions remain
the FC's task. Camera streaming/host vision integration needs its own software.

The ESC capacitor model is a reserved can, not an identified capacitance/rating.
Read the supplied part and ESC instructions. The selected ESC listing includes
a capacitor and cable set; reuse them only after verifying rating/pin order.

Wire OD and bend radii are allocated mechanical values. Small signal bends are
appropriate for flexible stranded wire; actual insulation/cable specifications
and solder-joint strain relief must be verified. Antenna paths are illustrative:
keep the supplied coax length and exposed active ends intact. Ground-test GPS,
compass and2.4GHz camera/RC coexistence; no RF or thermal result is claimed.

Nominal solid checks exclude4mm at lead endpoints because mating commercial
plug/pad geometry is unverified. The positive wire intentionally meets its
insulated SS14 allocation. Wire-to-wire contact and flexible tightening are
illustrative, not a production harness qualification. Props-off bench tests
are required; CAD and slicing do not establish flight safety.
''',encoding='utf-8')
(ROOT/'README.md').write_text(f'''# Drone open wired assembly —14October2026

Open `viewer/index.html` for the local3D model, component inspection, wire
visibility and exploded view. Open `docs/PRINT_AND_PURCHASE_LIST.html` for the
ten-file print list, all purchase/retention quantities, links and budget.

This revision removes the upper canopy, its four screws and carrier ears. It
adds44 illustrative wire/antenna routes, conventional component/material colors,
battery straps and ties. Receiver moves8mm left and the camera-only BEC14mm
right to permit retention without cutting the frame. Receiver tie channels are
in the new carrier only. All five frame STLs and the ESC adapter are byte-identical
to their corrected baselines; all motor centers and the existing PCB pattern stay.

Deliverables: colored named STEP, component STEP/meshes,10print-oriented watertight
STLs (13pieces), editable Blender,7renders including uncropped explosion, GLB,
offline self-contained viewer, exact-MPN FC BOM, purchasing/print CSVs and audits.
There is no newly generated native Fusion F3D in this revision. The unchanged
original native archive remains in the preserved source folder. STEP is editable
in Fusion but does not recreate the native feature history. New-part operations
and named parameters are supplied in `cad/parametric_part_plan.json`.

New accessory mass: {added:.2f}g solid PETG estimate at1.27g/cm³; actual printed
weight unknown. Existing five-part frame estimate118.79g PLA. Ten STLs pass
watertight, consistent-winding, single-component and mm orientation checks.
See `verification/open_wired_audit.json` for the actual nominal clearance scope.

Selected modules/charger:${core:.2f}; complete planning estimate:${total:.2f},
including unquoted PCB/assembly, accessories, filament, shipping and tax reserves.
This exceeds the$100budget by${total-100:.2f}. Access to tools is additional if
not already available. Actual spending:$0. Nothing was ordered or published.

Incoming battery/ESC/BEC/camera revisions, camera flex/heat sink, fastener thread
depth, actual printed mass/fit, strain relief, thermal/RF behavior and physical
board/flight tests remain required. The custom PCB is unbuilt. No flight-ready
claim is made. Historical `current_revision_UNSAFE` PCB sources must not be used.

Baseline: `Drone_Assembly_Casing_2026-10-14` review checkpoint, itself based on
the corrected8OctoberRevB sources and larger175x printable-joint master. Originals
and the earlier review ZIP remain unchanged. No hardware was scaled to fit;
presentation uses only the mandatory mm→m unit conversion.
''',encoding='utf-8')
(ROOT/'verification/budget_summary.json').write_text(json.dumps({'core_observed_usd':core,'complete_planning_usd':total,'budget_usd':100,'over_budget_usd':round(total-100,2),'spent_usd':0,'new_accessory_solid_PETG_g':added,'print_unique_files':len(prints),'printed_piece_count':sum(r['quantity'] for r in prints),'new_piece_count':7,'all_prices_USD':True,'not_a_checkout_quote':True},indent=2)+'\n')
with (ROOT/'README.md').open('a',encoding='utf-8') as f:
 if slice_data:f.write(f'\nPrusaSlicer accessory-set estimate: {slice_data["set_mass_g"]:.2f} g PETG, supports off; actual printed mass is unmeasured.\n')
 f.write('\nThe rear GPS saddle remains to raise the exposed antenna above electronics. The battery block depicts the intended pack envelope and is not a print part. The old frame fork landing faces are print foundations, not landing gear.\n')
# Clean prose spacing without changing URLs, MPNs or dimensional notation.
for path in [ROOT/'README.md',D/'WIRING_NOTES.md',D/'PRINT_AND_PURCHASE_LIST.html']:
 text=path.read_text(encoding='utf-8')
 for a,b in [('14October2026','14 October 2026'),('14 October2026','14 October 2026'),('8OctoberRevB','8 October RevB'),('8October','8 October'),('8October2026','8 October 2026'),('corrected8October','corrected 8 October'),('corrected8','corrected 8'),('10print','10 print'),('13pieces','13 pieces'),('7renders','7 renders'),('44illustrative','44 illustrative'),('44routed','44 routed'),('44 routed leads','44 routed leads'),('12motor','12 motor'),('500mA','500 mA'),('full25yd','full 25 yd'),('cut2×','cut 2×'),('Seeed external5V','Seeed external 5 V'),('page ↗','page ↗'),('the$100budget','the $100 budget'),('$100budget','$100 budget'),('versus$100','versus $100'),('118.79g','118.79 g'),('at1.27g/cm³','at 1.27 g/cm³'),('47-reference','47-reference'),('Step','Step')]:text=text.replace(a,b)
 for a,b in [('—14','— 14'),('local3D','local 3D'),('adds44','adds 44'),('moves8mm','moves 8 mm'),('BEC14mm','BEC 14 mm'),('meshes,10','meshes, 10'),('Blender,7','Blender, 7'),('23.19g','23.19 g'),('estimate118.79','estimate 118.79'),('charger:$','charger: $'),('estimate:$','estimate: $'),('by$','by $'),('spending:$','spending: $'),('larger175x','larger 175x'),('at1.27','at 1.27'),('supports off','supports off'),('four4','four 4')]:text=text.replace(a,b)
 path.write_text(text,encoding='utf-8')
print('Documentation, print list and purchase list saved.',core,total,added,flush=True)
