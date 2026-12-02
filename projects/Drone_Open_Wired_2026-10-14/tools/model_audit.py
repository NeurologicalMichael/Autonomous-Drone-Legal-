"""Measure native manufacturer geometry without rescaling and render source drawings."""
from pathlib import Path
import json,requests,fitz
from inspect_baseline import readstep,properties
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
ROOT=Path(__file__).absolute().parents[1]
records=[]
for rel in ['models/XIAO_manufacturer/Seeed Studio XIAO-ESP32-S3-Sense.step','models/Pololu_D24V5Fx.step','baseline/mechanical/Controller_RevB.step']:
 s=readstep(ROOT/rel);solids=[];e=TopExp_Explorer(s,TopAbs_SOLID)
 while e.More():solids.append(properties(e.Current()));e.Next()
 records.append({'file':rel,'assembly':properties(s),'solids':solids,'model_scaled':False})
(ROOT/'verification/model_geometry_audit.json').write_text(json.dumps(records,indent=2)+'\n')
for filename in ['OV5640_module_dimensions.pdf','Pololu_D24V5Fx_dimensions.pdf']:
 d=fitz.open(ROOT/'models'/filename)
 d[0].get_pixmap(matrix=fitz.Matrix(2,2)).save(ROOT/'verification'/(filename.replace('.pdf','.png')))
for key in ['RUSH_BEC_specification','RUSH_BEC_top_dimensions']:
 product=json.loads((ROOT/'models/RUSH_BEC_listing.json').read_text())['product']
 index=1 if key=='RUSH_BEC_specification' else 2
 url=product['images'][index]['src'];r=requests.get(url,timeout=25);r.raise_for_status();(ROOT/'models'/(key+'.jpg')).write_bytes(r.content)
print(json.dumps([{'file':r['file'],'bbox_mm':r['assembly']['bbox_mm'],'solids':len(r['solids'])} for r in records],indent=2),flush=True)
