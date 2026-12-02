from audit_helpers import *
with ZipFile(BASE/'sliced/Center_Body_0p2mm_PLA_Audit.3mf') as z:
 root=ET.fromstring(z.read('3D/3dmodel.model'));ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
 a=np.array([float(x) for x in root.find('m:build/m:item',ns).attrib['transform'].split()])
 b=np.array([float(x) for x in root.find('.//m:component',ns).attrib['transform'].split()])
 assert np.allclose(a[:9],np.eye(3).reshape(-1),atol=1e-8)
 offset=a[9:11]+b[9:11]
layers=parse_gcode(BASE/'sliced/plate_1.gcode',offset)
points=np.array([p for l in layers for s in l['segments'] for p in [s['a'],s['b']]])
registration=(points.min(axis=0)+points.max(axis=0))/2
assert np.linalg.norm(registration-[0,-2])<.002
for l in layers:
 for s in l['segments']:
  s['a']=(np.array(s['a'])-registration).tolist();s['b']=(np.array(s['b'])-registration).tolist()
offset=offset+registration
records=[]
for name,signs in SIGNS.items():
 for radius in [60.4,70.4]:
  best=1e9;worst=None
  for layer in layers:
   for s in local_segments(layer,signs):
    a,b=s['a'],s['b'];half=s['w']/2;dq=b[1]-a[1]
    # Conservative capsule/flat-layer solid bound for every extrusion bead.
    # Expand the screw grip's q range by bead radius before clipping its centerline.
    if abs(dq)<1e-12:
     if not -7.25-half<=a[1]<=7.25+half:continue
     f0,f1=0.,1.
    else:
     fs=sorted([(-7.25-half-a[1])/dq,(7.25+half-a[1])/dq]);f0=max(0.,fs[0]);f1=min(1.,fs[1])
     if f0>f1:continue
    rr=sorted([a[0]+(b[0]-a[0])*f0,a[0]+(b[0]-a[0])*f1])
    dr=0. if rr[0]<=radius<=rr[1] else min(abs(radius-rr[0]),abs(radius-rr[1]))
    dr=max(0.,dr-half);z0=layer['z']-s['h'];z1=layer['z'];dz=max(z0-5.,5.-z1,0.)
    distance=math.hypot(dr,dz)
    if distance<best:best=distance;worst={'layer_top_Z_mm':layer['z'],'feature':s['feature'],'Gcode_line':s['line'],'nominal_bead_width_mm':s['w']}
  records.append({'joint':name,'axis_r_printZ_mm':[radius,5.],'all_extrusion_beads_clear_M3_shank':bool(best>1.5),'conservative_clear_diameter_mm':2*best,'minimum_radial_margin_beyond_M3_shank_mm':best-1.5,'limiting_bead':worst})
result={'all_8_sliced_holes_clear':all(x['all_extrusion_beads_clear_M3_shank'] for x in records),'minimum_nominal_bead_clear_diameter_mm':min(x['conservative_clear_diameter_mm'] for x in records),'gcode_to_STL_XY_translation_mm':offset.tolist(),'holes':records,'method':'All actual G1/G2/G3 extrusion segments, in restored STL coordinates; XY bead capsules using emitted width and full emitted layer thickness. Conservative minimum clearance around the nominal transverse M3 shaft over the full 14.5 mm joint grip. Deposition/PLA shrinkage not physically tested.'}
(BASE/'Hole_Toolpath_Verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
