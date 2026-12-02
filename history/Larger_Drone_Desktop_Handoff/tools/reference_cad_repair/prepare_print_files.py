from pathlib import Path
import struct,collections,json,math,shutil,hashlib
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'revised'
p=OUT/'Center_Body_Assembly_Coordinates.stl';data=p.read_bytes();n=struct.unpack_from('<I',data,80)[0];assert len(data)==84+n*50
triangles=[list(struct.unpack_from('<12fH',data,84+50*i)) for i in range(n)]
# Preserve the supplied deck-down orientation; new fork tops now share its bed plane.
for t in triangles:
 for k in [0,3,6,9]:t[k+1]=-t[k+1];t[k+2]=-t[k+2]
points=[t[k:k+3] for t in triangles for k in [3,6,9]]
low=[min(v[k] for v in points) for k in range(3)];high=[max(v[k] for v in points) for k in range(3)]
shift=[(low[0]+high[0])/2,(low[1]+high[1])/2,low[2]]
output=bytearray(b'Large five-part drone: corrected body, mm, deck down, Z=0'.ljust(80,b' '));output.extend(struct.pack('<I',n))
for t in triangles:
 for k in [3,6,9]:
  for a in range(3):t[k+a]-=shift[a]
 output.extend(struct.pack('<12fH',*t))
newfile=OUT/'Center_Body_175x_Print_Fix.stl';newfile.write_bytes(output)
files=[newfile]
for name in ['Front_Left_Arm_175x_Clean.stl','Front_Right_Arm_175x_Clean.stl','Rear_Left_Arm_175x_Clean.stl','Rear_Right_Arm_175x_Clean.stl']:
 src=ROOT/'baseline'/name;dst=OUT/name;shutil.copy2(src,dst);assert src.read_bytes()==dst.read_bytes();files.append(dst)
results=[]
for p in files:
 raw=p.read_bytes();count=struct.unpack_from('<I',raw,80)[0];assert len(raw)==84+count*50
 edgecounts=collections.Counter();directions=collections.Counter();degenerate=0;volume=0;areas=collections.Counter();verts=set();adj=collections.defaultdict(set)
 lo=[1e8]*3;hi=[-1e8]*3
 for i in range(count):
  t=struct.unpack_from('<12fH',raw,84+50*i);vs=[tuple(t[k:k+3]) for k in [3,6,9]]
  for v in vs:
   verts.add(v)
   for a in range(3):lo[a]=min(lo[a],v[a]);hi[a]=max(hi[a],v[a])
  a,b,c=vs
  cross=((b[1]-a[1])*(c[2]-a[2])-(b[2]-a[2])*(c[1]-a[1]),(b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]),(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
  A=math.sqrt(sum(v*v for v in cross))*.5
  if A<1e-12:degenerate+=1
  if max(v[2] for v in vs)-min(v[2] for v in vs)<1e-5 and cross[2]<0:areas[round(vs[0][2],3)]+=A
  volume+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
  for a,b in zip(vs,vs[1:]+vs[:1]):
   key=tuple(sorted((a,b)));edgecounts[key]+=1;directions[key]+=1 if a<b else -1;adj[a].add(b);adj[b].add(a)
 boundary=sum(v==1 for v in edgecounts.values());nonmanifold=sum(v>2 for v in edgecounts.values());badwinding=sum(v!=0 for v in directions.values())
 components=0;seen=set()
 for start in verts:
  if start in seen:continue
  components+=1;queue=[start]
  while queue:
   v=queue.pop()
   if v in seen:continue
   seen.add(v);queue.extend(adj[v]-seen)
 result={'file':p.name,'triangles':count,'boundary_edges':boundary,'nonmanifold_edges':nonmanifold,'inconsistent_winding':badwinding,'degenerate_faces':degenerate,'connected_meshes':components,'volume_mm3':volume,'bounds_mm':[lo,hi],'print_dimensions_mm':[hi[a]-lo[a] for a in range(3)],'horizontal_downward_face_areas_by_print_Z_mm':dict(areas),'sha256':hashlib.sha256(raw).hexdigest()}
 results.append(result)
 assert not boundary and not nonmanifold and not badwinding and not degenerate and components==1 and volume>0,(p.name,result)
 assert lo[2]>=-1e-5 and max(result['print_dimensions_mm'][:2])+10<220
(OUT/'Mesh_Verification.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps([{k:x[k] for k in ['file','triangles','boundary_edges','connected_meshes','print_dimensions_mm','horizontal_downward_face_areas_by_print_Z_mm']} for x in results],indent=2))
