"""Technical diagrams and cost table from declared source/envelope values."""
from pathlib import Path
import json,csv,html
ROOT=Path(__file__).resolve().parents[1]
def svg(w,h):return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>text{{font-family:Arial,sans-serif;fill:#172c3d}}.label{{font-size:15px}}.small{{font-size:12px}}.title{{font-size:25px;font-weight:700}}</style><rect width="100%" height="100%" fill="#f8fafc"/>']
def text(s,x,y,value,cls='label',color=None):s.append(f'<text x="{x}" y="{y}" class="{cls}"'+(f' style="fill:{color}"' if color else '')+'>'+html.escape(value)+'</text>')
def rect(s,x,y,w,h,fill,stroke='#334155',radius=7):s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>')
def line(s,x,y,u,v,color='#334155',dash=''):s.append(f'<path d="M{x},{y} L{u},{v}" fill="none" stroke="{color}" stroke-width="2"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
def block(s,x,y,w,h,title,rows,fill='#e0edf5'):
 rect(s,x,y,w,h,fill);text(s,x+12,y+25,title)
 for i,row in enumerate(rows):text(s,x+12,y+48+20*i,row,'small')
def write(s,p):p.write_text('\n'.join(s+['</svg>'])+'\n',encoding='utf-8')
def main():
 s=svg(1160,900);text(s,30,40,'Revision B system wiring — exact FC pins, labeled external pads','title')
 text(s,30,68,'No orders / no physical assembly. Wire colors and ESC plug order must be verified.','small')
 block(s,30,115,210,105,'4S 850 mAh XT60',['14.8 V nominal / 16.8 V full','BAT+ and BAT− parallel branches','LiPo balance charger stays off aircraft'])
 block(s,310,115,290,105,'JHEMCU EM40A 4-in-1',['BAT+ / BAT− + rated capacitor','Actual SIGNAL 1..4 and GND pads','2–6S; no BEC; actual DShot300 test'])
 block(s,700,115,410,105,'4 brushless motors / 4024 two-blade props',['M1 rear-right CW     M2 front-right CCW','M3 rear-left CCW     M4 front-left CW','View from above: PCB FRONT / CAD +Y forward'])
 line(s,240,140,310,140,'#dc2626');line(s,240,195,310,195,'#172c3d');line(s,600,168,700,168,'#2563eb');text(s,611,158,'3 phase / motor','small')
 block(s,30,285,210,105,'Pololu D24V5F5 buck',['VIN ← battery BAT+; GND common','VOUT regulated 5 V / 500 mA','SHDN unused; insulate PCB'])
 line(s,80,220,80,285,'#dc2626');line(s,210,220,210,285,'#172c3d')
 block(s,310,280,360,275,'STM32F405 controller — revision B',['J6.1  5 V IN     J6.2 GND','J6.3  BAT_RAW sense only','J3.1 / .2 / .3 / .4  M1 / M2 / M3 / M4','J3.5  ESC signal GND','J4.1/.2  GPS 5 V/GND','J4.3 ← GPS TX      J4.4 → GPS RX','J8.1/.2 RX 5 V/GND; J8.3 ← iBUS','J9.3 SCL / .4 SDA; .2 GND','Onboard ICM-20602 + BME280'], '#dbeafe')
 line(s,240,320,310,320,'#dc2626');line(s,240,365,310,365,'#172c3d');text(s,247,308,'5 V','small')
 line(s,268,140,268,340,'#b45309');line(s,268,340,310,340,'#b45309');line(s,240,140,268,140,'#b45309');text(s,272,263,'raw sense','small')
 line(s,455,220,455,280,'#2563eb');text(s,468,252,'4 signals + GND','small')
 block(s,750,285,360,125,'Flywoo GM10 Nano V3 with compass',['Actual module 5V / GND / TX / RX → J4','Actual SDA / SCL → J9.4 / J9.3','J9.1 (3.3 V) UNUSED; powered via J4','Check 6-pad labels / compass ID / 3.3 V bus'])
 line(s,670,390,750,330,'#2563eb');text(s,681,392,'UART + I²C','small')
 block(s,750,465,360,125,'FS-iA6B ↔ FS-i6 six-channel radio',['iBUS SERVO output → J8.3; 5V/GND','J8.4 unused; do not use SENS port','Four controls + ARM ch5 + modes ch6','Prove RF-loss detection with props off'])
 line(s,670,445,750,490,'#2563eb')
 block(s,30,645,320,115,'SWD probe / candidate Tiny2040',['J1.1 3.3 V reference; target separately powered','J1.2 SWDIO ← Tiny GPIO3; .4 SWCLK ← GPIO2','J1.10 NRST ← optional GPIO1; GND common','Verify actual probe; never supply 5 V to 3.3 V'])
 line(s,350,685,410,555,'#7c3aed')
 block(s,480,645,280,115,'Micro-USB host / Configurator',['J7 data / ground / VBUS detection','USB VBUS ≠ FC 5 V rail','External regulated 5 V still required','Detach/attach gated by buffered VBUS'])
 line(s,540,645,540,555,'#7c3aed')
 block(s,820,645,290,115,'Common ground / sequencing',['Buck, FC, ESC, GPS, RX share GND','Never connect raw LiPo to 5 V IN','Disconnect sense if FC 5 V is absent','Default disarmed; BENCH build cannot arm'], '#fef3c7')
 text(s,30,821,'FC connector pad numbers come from final_netlist.xml. Use assembly.svg and continuity checks to establish physical pin 1.','small')
 text(s,30,846,'ESC connector order and module wire colors are intentionally unspecified because the actual hardware revision has not been inspected.','small')
 write(s,ROOT/'docs/system_wiring.svg')
 fit=json.loads((ROOT/'verification/populated_fit.json').read_text());s=svg(1200,780)
 text(s,30,40,'Mechanical integration — measured locations and declared envelopes','title');text(s,30,65,'Envelope drawing in mm; frame outline is a bound, not a substitute for the supplied STEP assembly.','small')
 cx,cy,scale=340,390,1.3
 def xy(x,y):return cx+x*scale,cy-y*scale
 rect(s,*xy(-188,191.57),375.983*scale,383.139*scale,'#f1f5f9','#94a3b8',0)
 for x in [-164.924174,164.924174]:
  for y in [-170.745027,170.745027]:
   u,v=xy(x,y);line(s,cx,cy,u,v,'#a3afbf','4 5');s.append(f'<circle cx="{u}" cy="{v}" r="{50.8*scale}" fill="none" stroke="#64748b" stroke-dasharray="5 4"/>');s.append(f'<circle cx="{u}" cy="{v}" r="11.7" fill="#cbd5e1"/>')
 colors={'battery_envelope':'#fbbf24','receiver_envelope':'#6ee7b7','gps_envelope':'#c4b5fd','populated_fc':'#93c5fd','esc_adapter':'#fecaca','esc_envelope':'#fda4af'}
 for name in ['battery_envelope','receiver_envelope','gps_envelope','populated_fc','esc_adapter','esc_envelope']:
  b=fit['components'][name];u,v=xy(b[0],b[4]);rect(s,u,v,(b[3]-b[0])*scale,(b[4]-b[1])*scale,colors[name],radius=0)
 for x in [-17.5,17.5]:
  for y in [-19,19]:u,v=xy(x,y);s.append(f'<circle cx="{u}" cy="{v}" r="2.4" fill="white" stroke="#334155"/>')
 line(s,cx,125,cx,90,'#172c3d');text(s,cx-35,81,'FRONT +Y','small');text(s,70,712,'Motor axes: ±164.924 X / ±170.745 Y; 4-inch prop swept circles shown.','small')
 for i,(name,label) in enumerate([('battery_envelope','Battery 32 × 61 × 31'),('receiver_envelope','RX 28 × 50 × 17'),('gps_envelope','GPS 12 × 17 × 5'),('populated_fc','Populated FC'),('esc_adapter','45 × 44 × 2 adapter'),('esc_envelope','ESC 27 × 29 × 7.6')]):
  rect(s,650,100+i*30,16,16,colors[name]);text(s,678,113+i*30,label,'small')
 text(s,650,330,'Central stack side view (z height, mm)','label')
 baseline=640;zscale=6
 for name,x,y,z,dx,dy,dz in [('Frame',730,0,-5,230,0,9),('FC',775,0,12,140,0,1.6),('Tallest FC envelope',810,0,13.6,70,0,5.195),('Adapter',762,0,28.6,166,0,2),('ESC',795,0,33.6,100,0,7.6)]:
  rect(s,x,baseline-(z+dz)*zscale,dx,dz*zscale,'#e2e8f0' if name=='Frame' else '#bfdbfe',radius=0);text(s,940 if name=='Tallest FC envelope' else 970,baseline-(z+dz/2)*zscale+4,f'{name}: {z:g}..{z+dz:g}','small')
 for x in [772,920]:
  rect(s,x,baseline-12*zscale,6,8*zscale,'#cbd5e1',radius=0);rect(s,x,baseline-28.6*zscale,6,15*zscale,'#cbd5e1',radius=0)
 for x in [800,885]:rect(s,x,baseline-33.6*zscale,6,3*zscale,'#cbd5e1',radius=0)
 text(s,650,684,'8 mm lower spacers / 15 mm upper / 3 mm ESC spacers','small');text(s,650,710,'9.805 mm tallest-FC clearance beneath adapter','small');text(s,650,736,'Physical plug bends, shrinkage, strength and thrust still require tests.','small')
 write(s,ROOT/'docs/integration_envelopes.svg')
 rows=[('Four EX1404 2750KV motors',1,38.99,'Observed','https://speedyfpv.com/products/4x-happymodel-ex1404-3-4s-brushless-motor-1-5mm-shaft-2750kv-3500-4800kv'),('JHEMCU EM40A ESC',1,31.99,'Observed','https://speedyfpv.com/products/jhemcu-em-40a-40a-4-in-1-brushless-esc-2-6s-20x20mm'),('Gemfan4024 1.5mm pack8',1,5.49,'Observed','https://www.getfpv.com/gemfan-hurricane-4024-durable-2-blade-propeller-1-5mm-shaft-set-of-8.html'),('Flywoo GM10 Nano V3 compass',1,20.99,'Observed','https://flywoo.net/products/goku-gm10-nano-v3-gps-w-compass'),('FlySky FS-i6 + FS-iA6B',1,70.49,'Observed','https://www.getfpv.com/flysky-fs-i6-afhds-6ch-transmitter-and-6ch-fs-ia6b-receiver.html'),('RDQ850-14.8-75-XT60',1,26.49,'Observed','https://www.racedayquads.com/products/rdq-series-850mah-4s-75c-fpv-drone-battery-xt30-or-xt60'),('Pololu D24V5F5',1,8.95,'Observed','https://www.pololu.com/product/2843'),('ToolkitRC M4AC XT60',1,38.99,'Observed','https://www.getfpv.com/toolkitrc-m4ac-30w-2-5a-compact-ac-balance-charger-xt60.html'),('All board components/MOQs',1,45,'UNQUOTED allowance',''),('4-layer PCB batch',1,15,'UNQUOTED allowance',''),('Assembly/stencil',1,60,'UNQUOTED allowance',''),('Aircraft accessories',1,30,'UNQUOTED allowance',''),('Filament consumed',1,3,'UNQUOTED allowance',''),('Combined shipping',1,40,'UNQUOTED allowance',''),('Tax/tariff reserve',1,39.54,'UNQUOTED allowance','')]
 with (ROOT/'bom/additional_parts_budget.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['Item','Purchase_Quantity','Line_USD','Price_Basis','Purchase_URL','Ownership','Date']);w.writerows([(*r,'Not confirmed owned / allowance','2026-10-08') for r in rows])
 assert round(sum(r[2] for r in rows[:8]),2)==242.38 and round(sum(r[2] for r in rows),2)==474.92
 (ROOT/'bom/budget_summary.json').write_text(json.dumps({'budget_usd':100,'observed_core_usd':242.38,'planning_total_usd':474.92,'planning_shortfall_usd':374.92,'actual_spending_usd':0,'delivered_final_total':'UNKNOWN; unquoted items, shipping, tax and assembly','bench_equipment':'Ownership unknown; purchase cost not quoted or included'},indent=2)+'\n')
 print('Created wiring/envelope SVGs and reconciled budget CSV/JSON.')
if __name__=='__main__':main()
