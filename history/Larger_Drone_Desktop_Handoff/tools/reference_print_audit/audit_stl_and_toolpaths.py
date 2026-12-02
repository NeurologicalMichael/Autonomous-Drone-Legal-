"""Read-only audit of the final print STL and independently generated Bambu G-code."""
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import json,struct,math,re,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent; ROOT=BASE.parent
STL=ROOT/'revised/Center_Body_175x_Print_Fix.stl'
RES=.05; RMIN=30.; RMAX=78.; QMIN=-16.; QMAX=16.
NX=round((RMAX-RMIN)/RES); NY=round((QMAX-QMIN)/RES)
SIGNS={'Front_Right':(1,1),'Front_Left':(-1,1),'Rear_Left':(-1,-1),'Rear_Right':(1,-1)}
RAD=math.hypot(85,88)

def load_stl(path):
 raw=path.read_bytes();n=struct.unpack_from('<I',raw,80)[0];assert len(raw)==84+50*n
 dtype=np.dtype([('normal','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')])
 return np.frombuffer(raw,dtype=dtype,count=n,offset=84)['v'].astype(float)

def basis(signs):
 sx,sy=signs
 # Print file is native assembly rotated 180 degrees about X and grounded.
 return np.array([sx*85/RAD,-sy*88/RAD]),np.array([-sy*88/RAD,-sx*85/RAD])

def local(v,signs):
 u,t=basis(signs);out=np.empty_like(v)
 out[...,0]=v[...,:2]@u;out[...,1]=v[...,:2]@t;out[...,2]=v[...,2]
 return out

def sections(v,station,axis=2):
 ts=v[(v[:,:,axis].min(axis=1)<=station)&(v[:,:,axis].max(axis=1)>station)]
 points=np.full((len(ts),2,3),np.nan);counts=np.zeros(len(ts),int)
 for i,j in [(0,1),(1,2),(2,0)]:
  a,b=ts[:,i],ts[:,j]
  mask=((a[:,axis]<=station)&(station<b[:,axis]))|((b[:,axis]<=station)&(station<a[:,axis]))
  indices=np.flatnonzero(mask)
  p=a[mask]+(b[mask]-a[mask])*((station-a[mask,axis])/(b[mask,axis]-a[mask,axis]))[:,None]
  points[indices,counts[indices]]=p;counts[indices]+=1
 assert np.all(counts==2)
 axes=[a for a in range(3) if a!=axis]
 return points[:,:,axes]

def raster_sections(ss):
 result=np.zeros((NY,NX),bool);a,b=ss[:,0],ss[:,1]
 for row in range(NY):
  y=QMIN+(row+.5)*RES
  select=((a[:,1]<=y)&(y<b[:,1]))|((b[:,1]<=y)&(y<a[:,1]))
  aa,bb=a[select],b[select]
  xs=np.sort(aa[:,0]+(bb[:,0]-aa[:,0])*(y-aa[:,1])/(bb[:,1]-aa[:,1]))
  assert len(xs)%2==0,(row,len(xs))
  for x0,x1 in zip(xs[::2],xs[1::2]):
   left=max(0,int(math.ceil((x0-RMIN)/RES-.5)));right=min(NX,int(math.ceil((x1-RMIN)/RES-.5)))
   if right>left:result[row,left:right]=True
 return result

def dilate(mask,dist):
 result=np.zeros_like(mask);radius=math.ceil(dist/RES)
 for dy in range(-radius,radius+1):
  for dx in range(-radius,radius+1):
   if math.hypot(dx,dy)*RES>dist:continue
   y0=max(0,dy);y1=min(NY,NY+dy);x0=max(0,dx);x1=min(NX,NX+dx)
   result[y0:y1,x0:x1]|=mask[y0-dy:y1-dy,x0-dx:x1-dx]
 return result

def components(mask,previous):
 parents=[];area=[];contact=[];last=[]
 def root(i):
  while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
  return i
 for y,row in enumerate(mask):
  changes=np.flatnonzero(np.r_[False,row,False][1:]!=np.r_[False,row,False][:-1]);current=[]
  for x0,x1 in zip(changes[::2],changes[1::2]):
   i=len(parents);parents.append(i);area.append(int(x1-x0));contact.append(int(previous[y,x0:x1].sum()));current.append((x0,x1,i))
   for l0,l1,j in last:
    if x0>l1 or l0>x1:continue
    ri,rj=root(i),root(j)
    if ri!=rj:parents[rj]=ri;area[ri]+=area[rj];contact[ri]+=contact[rj]
  last=current
 return [{'area_mm2':area[i]*RES**2,'contact_previous_mm2':contact[i]*RES**2} for i in range(len(parents)) if root(i)==i]

def hole_section(ss,center):
 a,b=ss[:,0],ss[:,1];d=b-a;den=(d*d).sum(axis=1)
 use=den>1e-16;a,b,d,den=a[use],b[use],d[use],den[use]
 f=np.clip(((center-a)*d).sum(axis=1)/den,0,1)
 clear=float(np.linalg.norm(a+d*f[:,None]-center,axis=1).min())
 z=center[1];select=((a[:,1]<=z)&(z<b[:,1]))|((b[:,1]<=z)&(z<a[:,1]))
 aa,bb=a[select],b[select];xs=aa[:,0]+(bb[:,0]-aa[:,0])*(z-aa[:,1])/(bb[:,1]-aa[:,1])
 inside=bool(np.sum(xs<center[0])%2)
 points=ss.reshape(-1,2);dist=np.linalg.norm(points-center,axis=1)
 points=points[np.abs(dist-1.7)<.004];assert len(points)>=6
 xy=points-center;fit=np.linalg.lstsq(np.c_[2*xy[:,0],2*xy[:,1],np.ones(len(xy))],(xy*xy).sum(axis=1),rcond=None)[0]
 fitted=center+fit[:2]
 return {'axis_in_void':not inside,'minimum_clear_radius_mm':clear,'fitted_center_r_printZ_mm':fitted.tolist(),'fitted_diameter_mm':2*math.sqrt(fit[2]+sum(fit[:2]**2))}

def parse_gcode(path,offset):
 layers=[];cur=None;feature='';width=.42;height=.2;x=y=z=0.;relative_e=False;relative_xyz=False;e=0.
 for lineno,line in enumerate(path.read_text().splitlines(),1):
  if line.startswith('; Z_HEIGHT:'):cur={'z':float(line.split(':')[1]),'segments':[]};layers.append(cur)
  if line.startswith('; FEATURE:'):feature=line.split(':',1)[1].strip()
  if line.startswith('; LINE_WIDTH:'):width=float(line.split(':')[1])
  if line.startswith('; LAYER_HEIGHT:'):height=float(line.split(':')[1])
  s=line.split(';')[0].strip()
  if not s:continue
  command=s.split()[0];vals={k:float(v) for k,v in re.findall(r'([XYZEFIJR])([+-]?(?:\d+(?:\.\d*)?|\.\d+))',s)}
  if command=='M83':relative_e=True
  if command=='M82':relative_e=False
  if command=='G90':relative_xyz=False
  if command=='G91':relative_xyz=True
  if command=='G92':e=vals.get('E',e);x=vals.get('X',x);y=vals.get('Y',y);z=vals.get('Z',z)
  if command not in ('G0','G1','G2','G3'):continue
  nx=vals.get('X',0)+x if relative_xyz else vals.get('X',x)
  ny=vals.get('Y',0)+y if relative_xyz else vals.get('Y',y)
  nz=vals.get('Z',0)+z if relative_xyz else vals.get('Z',z)
  de=vals.get('E',0.) if relative_e else vals.get('E',e)-e
  if 'E' in vals:e=e+vals['E'] if relative_e else vals['E']
  if de>1e-7 and cur and feature not in ('Custom','Flush','Skirt','Brim') and math.hypot(nx-x,ny-y)>1e-6:
   pts=[(x,y),(nx,ny)]
   if command in ('G2','G3') and ('I' in vals or 'J' in vals):
    cx,cy=x+vals.get('I',0),y+vals.get('J',0);rad=math.hypot(x-cx,y-cy)
    a=math.atan2(y-cy,x-cx);b=math.atan2(ny-cy,nx-cx);sweep=(b-a)%(2*math.pi)
    if command=='G2':sweep=-((a-b)%(2*math.pi))
    if math.hypot(nx-x,ny-y)<1e-5:sweep=(-1 if command=='G2' else 1)*2*math.pi
    n=max(2,math.ceil(abs(sweep)*rad/.08));pts=[(cx+rad*math.cos(a+sweep*i/n),cy+rad*math.sin(a+sweep*i/n)) for i in range(n+1)]
   for u,v in zip(pts,pts[1:]):cur['segments'].append({'a':[u[0]-offset[0],u[1]-offset[1]],'b':[v[0]-offset[0],v[1]-offset[1]],'w':width,'h':height,'feature':feature,'line':lineno})
  x,y,z=nx,ny,nz
 return layers

def local_segments(layer,signs):
 u,t=basis(signs);result=[]
 for seg in layer['segments']:
  a=np.array(seg['a']);b=np.array(seg['b']);a=np.array([a@u,a@t]);b=np.array([b@u,b@t]);w=seg['w']
  if min(a[0],b[0])-w>RMAX or max(a[0],b[0])+w<RMIN or min(a[1],b[1])-w>QMAX or max(a[1],b[1])+w<QMIN:continue
  result.append({**seg,'a':a,'b':b})
 return result

def bead_mask(segments):
 im=Image.new('1',(NX,NY));draw=ImageDraw.Draw(im)
 for s in segments:
  a,b=s['a'],s['b'];d=b-a;length=np.linalg.norm(d)
  if length<1e-10:continue
  normal=np.array([-d[1],d[0]])/length*s['w']/2
  points=[tuple((p-[RMIN,QMIN])/RES) for p in [a+normal,b+normal,b-normal,a-normal]];draw.polygon(points,fill=1)
  for p in (a,b):
   px,py=(p-[RMIN,QMIN])/RES;rad=s['w']/2/RES;draw.ellipse([px-rad,py-rad,px+rad,py+rad],fill=1)
 return np.array(im,dtype=bool)

v=load_stl(STL);settings=json.loads((BASE/'Input_Settings.json').read_text());assert hashlib.sha256(STL.read_bytes()).hexdigest()==settings['input_sha256']
with ZipFile(BASE/'sliced/Center_Body_0p2mm_PLA_Audit.3mf') as z:
 root=ET.fromstring(z.read('3D/3dmodel.model'));ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
 item=root.find('m:build/m:item',ns);transform=np.array([float(x) for x in item.attrib['transform'].split()])
 assert np.allclose(transform[:9],np.eye(3).reshape(-1),atol=1e-8),'Unexpected plate rotation/scaling'
 component=root.find('.//m:component',ns);part_transform=np.array([float(x) for x in component.attrib['transform'].split()])
 assert np.allclose(part_transform[:9],np.eye(3).reshape(-1),atol=1e-8)
 offset=transform[9:11]+part_transform[9:11]
 cfg=json.loads(z.read('Metadata/project_settings.config'));assert str(cfg['enable_support'])=='0'
 # Mesh export is the unaltered STL, recentered internally by -4.5 mm in Z.
 tree=ET.fromstring(z.read('3D/Objects/object_1.model'));vertices=tree.findall('.//m:vertex',ns);tris=tree.findall('.//m:triangle',ns)
 p=np.array([[float(x.attrib[k]) for k in ['x','y','z']] for x in vertices]);p+=part_transform[9:]+transform[9:];p[:,:2]-=offset
 inds=np.array([[int(x.attrib[k]) for k in ['v1','v2','v3']] for x in tris])
 exported=p[inds];assert exported.shape==v.shape
 # This Bambu export retains triangle and vertex order; compare every coordinate.
 mesh_serialization_error=float(np.max(np.abs(exported-v)))
 assert mesh_serialization_error<2e-5,'Slicer input differs from print STL'
 del exported,p,inds
layers=parse_gcode(BASE/'sliced/plate_1.gcode',offset);assert len(layers)==45
assert np.allclose([l['z'] for l in layers],np.arange(.2,9.01,.2),atol=.0001)
# Bambu's P1S toolpaths use a Y origin 2 mm below the displayed plate placement.
# Measure, rather than assume, the rigid registration from the symmetric exterior.
points=np.array([p for l in layers for s in l['segments'] for p in [s['a'],s['b']]])
registration=(points.min(axis=0)+points.max(axis=0))/2
assert np.linalg.norm(registration-[0,-2])<.002
for l in layers:
 for s in l['segments']:
  s['a']=(np.array(s['a'])-registration).tolist();s['b']=(np.array(s['b'])-registration).tolist()
offset=offset+registration
report={'input_sha256':settings['input_sha256'],'STL_unchanged':True,'slicer_triangle_geometry_unchanged':True,'maximum_slicer_mesh_serialization_error_mm':mesh_serialization_error,'plate_rotation_degrees':0,'XY_translation_mm':offset.tolist(),'no_supports_no_raft_no_brim':True,'layer_count':len(layers),'grid_resolution_mm':RES,'joint_ROI_r_q_mm':[RMIN,RMAX,QMIN,QMAX],'support_allowance_mm':.2+RES*math.sqrt(2)/2,'joints':{},'hole_checks':[],'method':'STL sections at each layer midpoint, even-odd fill on 0.05 mm grid; actual positive-extrusion G1/G2/G3 bead footprints. Prior layer grown by 45-degree layer advance plus half-pixel-diagonal tolerance. Floating components screened against direct preceding-layer contact. Not a deposition/material guarantee.'}
report['gcode_origin_registration_from_symmetric_exterior_mm']=registration.tolist()
images={}
orientation=json.loads((ROOT/'baseline/Print_Orientation.json').read_text())
for name,signs in SIGNS.items():
 mesh=local(v,signs);previous_geometry=None;previous_beads=None;rows=[]
 for layer in layers:
  zz=round(layer['z']-.1,5);geometry=raster_sections(sections(mesh,zz))
  segs=local_segments(layer,signs);beads=bead_mask(segs)
  geometric_bad=np.zeros_like(geometry);bead_bad=np.zeros_like(beads);floating_geometry=[];floating_beads=[]
  if previous_geometry is not None:
   geometric_bad=geometry&~dilate(previous_geometry,report['support_allowance_mm'])
   bead_bad=beads&~dilate(previous_beads,report['support_allowance_mm'])
   floating_geometry=[c for c in components(geometry,previous_geometry) if not c['contact_previous_mm2']]
   floating_beads=[c for c in components(beads,previous_beads) if not c['contact_previous_mm2']]
  rows.append({'layer_top_Z_mm':layer['z'],'section_midpoint_Z_mm':zz,'geometry_area_mm2':float(geometry.sum()*RES**2),'extrusion_area_mm2':float(beads.sum()*RES**2),'extrusion_segment_count':len(segs),'geometry_growth_exceedance_mm2':float(geometric_bad.sum()*RES**2),'bead_growth_exceedance_mm2':float(bead_bad.sum()*RES**2),'floating_geometry':floating_geometry,'floating_beads_in_ROI':floating_beads,'bridge_segments_in_ROI':sum('bridge' in s['feature'].lower() for s in segs)})
  if layer['z'] in [.2,2.6,4.,5.,6.4,7.4,9.]:images[(name,layer['z'])]=(beads,bead_bad)
  previous_geometry=geometry;previous_beads=beads
 # Check both full finger strips on the first-layer plane and at literal Z=0 faces.
 rr=RMIN+(np.arange(NX)+.5)*RES;qq=QMIN+(np.arange(NY)+.5)*RES
 first=raster_sections(sections(mesh,.0001));fingers=[]
 for q0 in [-5.95,5.95]:
  # The last millimeter contains the intentional entry chamfer: use the
  # uninterrupted central 0.4 mm strip rather than testing the chamfer void.
  strip=(rr[None,:]>=55.5)&(rr[None,:]<=75.3)&(np.abs(qq[:,None]-q0)<.2)
  triangles=mesh[(np.abs(mesh[:,:,2])<1e-6).all(axis=1)]
  # Literal flat faces at Z=0 spanning each finger, not merely a near-bed voxel.
  area=0.
  for tri in triangles:
   centroid=tri.mean(axis=0)
   if 55.4<=centroid[0]<=75.4 and (4.65<centroid[1]<7.25 if q0>0 else -7.25<centroid[1]<-4.65):
    a,b=tri[1,:2]-tri[0,:2],tri[2,:2]-tri[0,:2];area+=abs(a[0]*b[1]-a[1]*b[0])/2
  fingers.append({'q_center_mm':q0,'literal_bed_face_area_mm2':float(area),'first_section_strip_fully_solid':bool(first[strip].all()),'first_layer_has_extrusion':rows[0]['extrusion_area_mm2']>0})
  assert area>40 and first[strip].all()
 # Restore the actual printable arm mesh to the master's assembly coordinates.
 record=next(x for x in orientation if x['component']=='Arm_'+{(1,1):'NE',(-1,1):'NW',(-1,-1):'SW',(1,-1):'SE'}[signs])
 arm=load_stl(ROOT/'revised'/record['file']);rotation=np.array(record['rotation']);translation=np.array(record['translation_mm'])
 arm=(arm-translation)@rotation;arm[:,:,1]*=-1;arm[:,:,2]=4-arm[:,:,2];arm=local(arm,signs)
 for radius in [60.4,70.4]:
  center=np.array([radius,5.]);body_samples=[hole_section(sections(mesh,q,1),center) for q in [-7.2,-6.,-4.7,4.7,6.,7.2]]
  arm_samples=[hole_section(sections(arm,q,1),center) for q in [-4.3,-2.,0.,2.,4.3]]
  samples=body_samples+arm_samples
  assert all(x['axis_in_void'] and x['minimum_clear_radius_mm']>1.68 for x in samples)
  centers=np.array([x['fitted_center_r_printZ_mm'] for x in samples]);max_error=float(np.linalg.norm(centers-center,axis=1).max())
  assert max_error<.015
  report['hole_checks'].append({'joint':name,'axis_r_printZ_mm':center.tolist(),'body_planes_q_mm':[-7.2,-6.,-4.7,4.7,6.,7.2],'arm_planes_q_mm':[-4.3,-2.,0.,2.,4.3],'all_sampled_axes_open':True,'minimum_STL_clear_diameter_mm':2*min(x['minimum_clear_radius_mm'] for x in samples),'maximum_body_arm_center_error_mm':max_error,'body':body_samples,'arm':arm_samples})
 report['joints'][name]={'fingers':fingers,'first_layer_extrusion_area_mm2':rows[0]['extrusion_area_mm2'],'layers':rows,'floating_geometry_count':sum(len(x['floating_geometry']) for x in rows),'floating_bead_components_in_ROI':sum(len(x['floating_beads_in_ROI']) for x in rows),'max_geometry_growth_exceedance_mm2':max(x['geometry_growth_exceedance_mm2'] for x in rows),'max_bead_growth_exceedance_mm2':max(x['bead_growth_exceedance_mm2'] for x in rows)}
 print(name,{k:x for k,x in report['joints'][name].items() if k not in ['layers','fingers']},flush=True)

report['STL_unchanged']=hashlib.sha256(STL.read_bytes()).hexdigest()==settings['input_sha256'];assert report['STL_unchanged']
(BASE/'STL_Toolpath_Verification.json').write_text(json.dumps(report,indent=2)+'\n')
font='/System/Library/Fonts/Supplemental/Arial.ttf';f=ImageFont.truetype(font,21);small=ImageFont.truetype(font,15)
zs=[.2,2.6,4.,5.,6.4,7.4,9.];im=Image.new('RGB',(1990,1120),'#f7f8f9');d=ImageDraw.Draw(im)
d.text((25,15),'Corrected center body | actual Bambu toolpaths | all 45 layers checked',font=ImageFont.truetype(font,28),fill='#263239')
for row,name in enumerate(SIGNS):
 y=75+row*250;d.text((25,y),name.replace('_',' '),font=f,fill='#263239')
 for col,z in enumerate(zs):
  x=25+col*280;beads,bad=images[(name,z)];rgb=np.full((NY,NX,3),[42,51,60],np.uint8);rgb[beads]=[87,190,176];rgb[bad]=[236,107,75]
  tile=Image.fromarray(rgb[::-1]).resize((265,177),Image.Resampling.NEAREST);im.paste(tile,(x,y+50));d.text((x,y+27),f'Layer top Z={z:.1f} mm',font=small,fill='#263239')
d.text((25,1078),'Teal: extrusion. Orange: bead area outside the preceding layer + 45-degree allowance. No supports, raft or brim.',font=f,fill='#263239')
im.save(BASE/'Four_Joint_Layer_Preview.png')
print('Report written',BASE/'STL_Toolpath_Verification.json',flush=True)
