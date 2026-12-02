from pathlib import Path
import json, math
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT.parent / 'board-map-data.json').read_text())
PARTS = {p['ref']: p for p in DATA['parts']}
OUT = ROOT / 'assets'
OUT.mkdir(exist_ok=True)

VIEWS = {
 'cover': ([105,77,150,126], [], True),
 'full': ([105,77,150,126], [], False),
 'power': ([111,98.5,122,112], ['U3','C12','C13','C17'], False),
 'mcu': ([118.5,85,141,108], ['U1','C2','C3','C4','C5','C6','C7','C16'], False),
 'caps': ([105,77,150,126], [f'C{i}' for i in range(1,21)], False),
 'core': ([122,89,140.5,108], ['C2','C3','U1'], False),
 'clock': ([113,89,125,103], ['Y2','C9','C10'], False),
 'startup': ([117,84,148,104], ['SW1','C8','R1','J1'], False),
 'imu': ([118.5,104,131,115.5], ['U2','C1','C14','C15','R5'], False),
 'baro': ([132,109.5,142,118], ['U5','C18','C19','R12'], False),
 'usb': ([123,109,143,125], ['J7','U4','U6','C20'], False),
 'battery': ([105.5,85,116.5,100], ['J6','R2','R3','C11'], False),
 'connectors': ([105,77,150,126], ['J1','J3','J4','J5','J6','J7','J8','J9'], False),
}

metadata = {}
for name,(bounds,highlight,dark) in VIEWS.items():
    x0,y0,x1,y1=bounds
    scale=36
    w,h=round((x1-x0)*scale),round((y1-y0)*scale)
    bg='#132D35' if dark else '#FFFFFF'
    image=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(image)
    def point(x,y): return ((x-x0)*scale,(y-y0)*scale)
    def rect(xa,ya,xb,yb,fill=None,outline=None,width=1): d.rectangle([point(xa,ya),point(xb,yb)],fill=fill,outline=outline,width=width)
    if name in ('cover','full','caps','connectors'):
        rect(106,78,149,125,fill=bg,outline='#72959B' if dark else '#B5C6CB',width=2)
    for x,y,xx,yy,width,net in DATA['top_tracks']:
        d.line([point(x,y),point(xx,yy)],fill='#38606A' if dark else '#DCE5E8',width=max(2,round(width*scale)))
    for x,y,width,net in DATA['vias']:
        px,py=point(x,y); rr=width*scale/2
        d.ellipse([px-rr,py-rr,px+rr,py+rr],fill='#54777D' if dark else '#CAD6D9')
    for part in DATA['parts']:
        ref=part['ref']; x,y=part['x'],part['y']
        on=ref in highlight
        if ref.startswith('H'):
            px,py=point(x,y); rr=1.1*scale
            d.ellipse([px-rr,py-rr,px+rr,py+rr],fill=bg,outline='#8AA9AE' if dark else '#A3B6BB',width=3)
            continue
        color=('#E5B877' if dark else '#007D88') if on else ('#B7C6C7' if dark else '#9BAEB4')
        for pad in part['pads']:
            angle=math.radians(-pad['angle']); hw=pad['w']/2; hh=pad['h']/2
            pts=[]
            for dx,dy in [(-hw,-hh),(hw,-hh),(hw,hh),(-hw,hh)]:
                pts.append(point(pad['x']+dx*math.cos(angle)-dy*math.sin(angle),pad['y']+dx*math.sin(angle)+dy*math.cos(angle)))
            d.polygon(pts,fill=color)
        size={'U1':10,'U2':3,'U5':2.5,'U3':1.8,'U4':1.8,'U6':1.8}.get(ref)
        if size:
            rect(x-size/2,y-size/2,x+size/2,y+size/2,fill='#1D454E' if dark else '#F3F7F8',outline=color,width=3)
        if on:
            px,py=point(x,y); rr=(size/2+.6 if size else 1.1)*scale
            d.ellipse([px-rr,py-rr,px+rr,py+rr],outline='#007D88',width=3)
    image.save(OUT / (name+'.png'))
    metadata[name]={'bounds':bounds,'width':w,'height':h,'highlights':highlight}
(OUT/'views.json').write_text(json.dumps(metadata,indent=2))
print('Created',len(metadata),'board views from native PCB coordinates')
