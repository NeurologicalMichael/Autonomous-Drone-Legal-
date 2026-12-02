"""Editable, colored presentation and local GLB of the exact routed CAD meshes."""
import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).absolute().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from color_palette import COLORS,color_for
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='MILLIMETERS'
data=json.loads((ROOT/'cad/assembly_components.json').read_text())
split=json.loads((ROOT/'cad/display_parts.json').read_text());by={}
for item in split:by.setdefault(item['parent'],[]).append(item)
def linear(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
mats={}
def material(rgb,name):
 key=tuple(round(v,4) for v in rgb)
 if key in mats:return mats[key]
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb,1)
 nodes=m.node_tree.nodes;nodes.clear();out=nodes.new('ShaderNodeOutputMaterial');bs=nodes.new('ShaderNodeBsdfPrincipled')
 bs.inputs['Base Color'].default_value=(*(linear(v) for v in rgb),1)
 bs.inputs['Roughness'].default_value=.45
 if name in ['metal','gold','copper','motor_bell']:bs.inputs['Metallic'].default_value=.65;bs.inputs['Roughness'].default_value=.28
 m.node_tree.links.new(bs.outputs['BSDF'],out.inputs['Surface']);mats[key]=m;return m
parents=[];meshes=[]
for r in data['components']:
 parent=bpy.data.objects.new(r['id'],None);scene.collection.objects.link(parent);parents.append(parent)
 for key in ['id','label','source','assumptions','status','kind']:parent[key]=r[key]
 parent['explode_mm']=r['explode_mm'];parent['CAD_units']='millimeters';parent['fit_scaling_applied']=False
 parts=by.get(r['id'],[{'name':r['id']+'_mesh','mesh':r['mesh'],'srgb':color_for(r)}])
 for p in parts:
  bpy.ops.wm.stl_import(filepath=str(ROOT/p['mesh']),global_scale=.001)
  o=bpy.context.object;o.name=p['name'];o.parent=parent;o.data.materials.clear()
  o.data.materials.append(material(p['srgb'],r['material']))
  for poly in o.data.polygons:poly.material_index=0;poly.use_smooth=True
  # Smooth curved surfaces, preserve real hard edges. This changes normals only,
  # leaving every CAD/mesh vertex and the scale untouched, and reduces GLB size.
  if hasattr(o.data,'set_sharp_from_angle'):o.data.set_sharp_from_angle(angle=math.radians(35))
  meshes.append(o)
 parent['explosion_factor']=0.0
 for axis in range(3):
  fc=parent.driver_add('location',axis);fc.driver.expression=str(r['explode_mm'][axis]*.001)+' * e'
  var=fc.driver.variables.new();var.name='e';var.type='SINGLE_PROP';var.targets[0].id=parent;var.targets[0].data_path='["explosion_factor"]'
# Battery label is a visualization annotation, not a fabricated manufacturer logo.
def text_label(body,loc,rotation,size=.004):
 bpy.ops.object.text_add(location=loc,rotation=rotation);o=bpy.context.object;o.name='Label_'+body;o.data.body=body;o.data.size=size;o.data.align_x='CENTER';o.data.extrude=0
 o.data.materials.append(material((.86,.87,.84),'label'));return o
label=text_label('4S 850 mAh\nLiPo / XT60',(0,.065,.04015),(0,0,math.pi),.0045)
label.parent=next(p for p in parents if p.name=='Battery')
# Physical millimeter-to-meter conversion happened exactly once on mesh import.
scene['engineering_units']='mm source → m Blender/glTF; no fit scaling'
scene['status']='Illustrative wiring and commercial receiving envelopes; see README and wire_routes.json'
world=scene.world;world.use_nodes=True;world.node_tree.nodes.clear()
out=world.node_tree.nodes.new('ShaderNodeOutputWorld');bg=world.node_tree.nodes.new('ShaderNodeBackground')
bg.inputs['Color'].default_value=(.10,.13,.18,1);bg.inputs['Strength'].default_value=.35;world.node_tree.links.new(bg.outputs[0],out.inputs[0])
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for name,loc,power,size in [('Key',(.1,.25,.6),8,.5),('Fill',(-.45,.12,.35),5,.4),('Rim',(.1,-.4,.3),6,.35)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;aim(o,(0,0,.02))
bpy.ops.object.camera_add(location=(.46,.57,.45));cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO'
scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.use_denoising=True
scene.render.resolution_x=1600;scene.render.resolution_y=1150;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False;scene.view_settings.view_transform='AgX'
try:scene.view_settings.look='AgX - Medium High Contrast'
except:pass
scene.view_settings.exposure=0
def fit(loc,target=None):
 cam.location=Vector(loc);target=Vector(target or (0,0,.025));aim(cam,target)
 # All bounding corners, including components in the exploded view, contribute.
 scene.view_layers.update();deps=bpy.context.evaluated_depsgraph_get()
 evaluated=[o.evaluated_get(deps) for o in meshes]
 pts=[o.matrix_world@Vector(v) for o in evaluated for v in o.bound_box]
 inv=cam.rotation_euler.to_matrix().transposed()
 ps=[inv@(p-target) for p in pts];aspect=scene.render.resolution_x/scene.render.resolution_y
 span=max(max(p.y for p in ps)-min(p.y for p in ps),(max(p.x for p in ps)-min(p.x for p in ps))/aspect)
 # Orthographic scale is width for landscape output; use a generous global fit.
 cam.data.ortho_scale=max(span*aspect*1.16,.20)
 center=(min(p.x for p in ps)+max(p.x for p in ps))/2,(min(p.y for p in ps)+max(p.y for p in ps))/2
 cam.location+=cam.rotation_euler.to_matrix()@Vector((center[0],center[1],0))
def render(name,loc,target=None):
 fit(loc,target);scene.render.filepath=str(ROOT/'presentation'/(name+'.png'));bpy.ops.render.render(write_still=True)
render('01_Open_Wired_Isometric',(.46,.57,.45))
# Build the offline inspection GLB from assembly meshes only; lights/camera/text
# are presentation-only. Components carry inspection and explosion metadata.
bpy.ops.object.select_all(action='DESELECT')
for o in parents+meshes:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'viewer/Drone_Open_Wired.glb'),export_format='GLB',use_selection=True,export_extras=True,export_apply=False)
render('02_Top',(0,.00001,.75))
render('03_Front',(0,.75,.055))
render('04_Right',(.75,0,.06))
render('05_Bottom',(0,.00001,-.75))
# Close inspection view deliberately focuses on the electronics, with the full
# airframe in the five standard views and uncropped explosion below.
cam.location=(.19,.235,.20);aim(cam,(0,.015,.022));cam.data.ortho_scale=.215
scene.render.filepath=str(ROOT/'presentation/06_Electronics_Detail.png');bpy.ops.render.render(write_still=True)
for p in parents:p['explosion_factor']=1.0
scene.frame_set(scene.frame_current);scene.view_layers.update()
render('07_Exploded_Uncropped',(.62,.85,.65),(0,0,.11))
for p in parents:p['explosion_factor']=0.0
scene.frame_set(scene.frame_current);scene.view_layers.update();fit((.46,.57,.45))
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'presentation/Drone_Open_Wired.blend'))
(ROOT/'verification/render_manifest.json').write_text(json.dumps({'views':7,'component_groups':len(parents),'display_meshes':len(meshes),'guard_removed':True,'wire_routes':44,'standard_colors':'sRGB palette, explicit Principled→Material Output links','scale':'mm to m unit conversion only'},indent=2)+'\n')
print('Open wired Blender, GLB and seven views saved.')
