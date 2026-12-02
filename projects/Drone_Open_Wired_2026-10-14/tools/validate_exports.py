from pathlib import Path
import json,struct,re,hashlib
from cad_core import *
ROOT=Path(__file__).absolute().parents[1]
data=json.loads((ROOT/'cad/assembly_components.json').read_text());path=ROOT/'cad/Drone_Open_Wired_Colored.step'
s=readstep(path);p=properties(s);expected=sum(r['volume_mm3'] for r in data['components'])
text=path.read_text();colors=re.findall(r'COLOUR_RGB\([^;]+',text)
volume_tolerance=max(.5,expected*1e-5) # 10ppm accommodates B-rep integration/reimport rounding over hundreds of curved solids.
expected_bbox=[min(r['bbox_mm'][i] for r in data['components']) for i in range(3)]+[max(r['bbox_mm'][i+3] for r in data['components']) for i in range(3)]
bbox_error=max(abs(a-b) for a,b in zip(expected_bbox,p['bbox_mm']))
assert p['valid'];assert abs(p['volume_mm3']-expected)<volume_tolerance,(p['volume_mm3'],expected)
assert bbox_error<.01,(expected_bbox,p['bbox_mm'])
assert 400<p['bbox_mm'][3]-p['bbox_mm'][0]<600,p['bbox_mm']
assert len(colors)>8
raw=(ROOT/'viewer/Drone_Open_Wired.glb').read_bytes();magic,version,length=struct.unpack_from('<III',raw)
assert magic==0x46546c67 and version==2 and length==len(raw)
n,kind=struct.unpack_from('<II',raw,12);assert kind==0x4e4f534a
glb=json.loads(raw[20:20+n]);groups=[node for node in glb['nodes'] if node.get('extras',{}).get('id')]
assert len(groups)==len(data['components'])
assert all(not n.get('extras',{}).get('fit_scaling_applied') for n in groups)
rgb={tuple(m.get('pbrMetallicRoughness',{}).get('baseColorFactor',[1,1,1,1])[:3]) for m in glb['materials']}
assert len(rgb)>8
def local_matrix(node):
 if 'matrix' in node:return np.array(node['matrix']).reshape((4,4),order='F')
 x,y,z,w=node.get('rotation',[0,0,0,1]);rot=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
 m=np.eye(4);m[:3,:3]=rot@np.diag(node.get('scale',[1,1,1]));m[:3,3]=node.get('translation',[0,0,0]);return m
corners=[]
def visit(index,parent):
 node=glb['nodes'][index];matrix=parent@local_matrix(node)
 if 'mesh' in node:
  for primitive in glb['meshes'][node['mesh']]['primitives']:
   acc=glb['accessors'][primitive['attributes']['POSITION']]
   for x in [acc['min'][0],acc['max'][0]]:
    for y in [acc['min'][1],acc['max'][1]]:
     for z in [acc['min'][2],acc['max'][2]]:corners.append((matrix@np.array([x,y,z,1]))[:3])
 for child in node.get('children',[]):visit(child,matrix)
for index in glb['scenes'][glb.get('scene',0)]['nodes']:visit(index,np.eye(4))
world=np.array(corners);world_bbox=np.r_[world.min(axis=0),world.max(axis=0)]
# STL importer may retain millimeter vertices under a0.001 node scale. Validate
# fully composed world transforms, rather than assuming raw accessor units.
stl_bounds=[]
for r in data['components']:
 blob=(ROOT/r['mesh']).read_bytes();count=struct.unpack_from('<I',blob,80)[0]
 tri=np.frombuffer(blob,dtype=np.dtype([('normal','<f4',(3,)),('vertices','<f4',(3,3)),('attribute','<u2')]),offset=84,count=count)
 verts=tri['vertices'].reshape((-1,3));stl_bounds.append((verts.min(axis=0),verts.max(axis=0)))
lo=np.array([b[0] for b in stl_bounds]).min(axis=0);hi=np.array([b[1] for b in stl_bounds]).max(axis=0)
expected_world=np.array([lo[0],lo[2],-hi[1],hi[0],hi[2],-lo[1]])*.001
world_error=float(np.max(np.abs(world_bbox-expected_world)))
assert world_error<.0001,('GLB world-coordinate/unit mismatch',world_bbox,expected_world)
out={'STEP':{'valid':p['valid'],'solid_count':len(solids(s)),'bbox_mm':p['bbox_mm'],'bbox_max_error_mm':bbox_error,'volume_error_mm3':p['volume_mm3']-expected,'volume_relative_error_ppm':abs(p['volume_mm3']-expected)/expected*1e6,'volume_tolerance_ppm':10,'color_definitions':len(colors),'bytes':path.stat().st_size},
 'GLB':{'version':version,'bytes':length,'component_groups':len(groups),'materials':len(glb['materials']),'distinct_colors':len(rgb),'world_bbox_m':world_bbox.tolist(),'world_bbox_error_m':world_error,'unit_conversion_check':'PASS composed node transforms versus source meshes','fit_scaling':'NONE'},
 'no_guard_in_model':not any(n['extras']['id']=='Vented_Removable_Canopy' for n in groups)}
(ROOT/'verification/export_validation.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2),flush=True)
