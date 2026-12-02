import re, json, math
from pathlib import Path
ROOT=Path(__file__).resolve().parent
raw=(ROOT/'Finished Autonomous Drone PCB.kicad_pcb').read_text()
tokens=re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',raw)
stack=[];root=None
for token in tokens:
    if token=='(':
        node=[]
        if stack:stack[-1].append(node)
        else:root=node
        stack.append(node)
    elif token==')':stack.pop()
    else:
        value=json.loads(token) if token.startswith('"') else token
        stack[-1].append(value)
def children(node,key):return [x for x in node if isinstance(x,list) and x and x[0]==key]
def one(node,key):
    items=children(node,key)
    return items[0] if items else []
mounts=[];parts=[];outline=[];models=[]
for fp in children(root,'footprint'):
    props={x[1]:x[2] for x in children(fp,'property')}
    at=one(fp,'at');x,y=map(float,at[1:3]);angle=float(at[3]) if len(at)>3 else 0
    pads=[]
    for p in children(fp,'pad'):
        pat=one(p,'at');localx,localy=map(float,pat[1:3])
        co,si=math.cos(math.radians(angle)),math.sin(math.radians(angle))
        drill=one(p,'drill')
        pads.append({'name':p[1],'type':p[2],'xy_mm':[x+co*localx-si*localy,y+si*localx+co*localy],
                     'drill_mm':drill[1:] if drill else None,'size_mm':one(p,'size')[1:]})
    item={'reference':props.get('Reference'),'value':props.get('Value'),'footprint':fp[1],'position_mm':[x,y],
          'rotation_deg':angle,'layer':one(fp,'layer')[1:],'datasheet':props.get('Datasheet'),'pads':pads}
    if fp[1].startswith('MountingHole'):mounts.append(item)
    else:parts.append(item)
    models.extend({'reference':props.get('Reference'),'path':m[1],'offset':one(m,'offset')[1:],'scale':one(m,'scale')[1:]} for m in children(fp,'model'))
for key in ['gr_line','gr_rect','gr_arc','gr_circle','gr_poly']:
    for g in children(root,key):
        if one(g,'layer')[1:]!=['Edge.Cuts']:continue
        row={'type':key}
        for f in ['start','end','mid','center','pts']:
            value=one(g,f)
            if value:row[f]=value[1:]
        outline.append(row)
xs=[p['pads'][0]['xy_mm'][0] for p in mounts];ys=[p['pads'][0]['xy_mm'][1] for p in mounts]
result={'board_thickness_mm':one(one(root,'general'),'thickness')[1:],'mounts':mounts,
        'mount_span_XY_mm':[max(xs)-min(xs),max(ys)-min(ys)],'outline':outline,'parts':parts,'model_references':models}
(ROOT/'PCB_Mechanical_Inspection.json').write_text(json.dumps(result,indent=2))
print(json.dumps({k:result[k] for k in ['board_thickness_mm','mounts','mount_span_XY_mm','outline','model_references']},indent=2))
