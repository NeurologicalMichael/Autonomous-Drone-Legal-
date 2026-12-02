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

