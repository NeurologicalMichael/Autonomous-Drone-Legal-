"""Blender presentation of real checkpoint meshes, without fit scaling."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).absolute().parents[1]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='MILLIMETERS'
palette={'frame':(.075,.1,.13,1),'printed':(.04,.28,.34,1),'casing':(.055,.32,.37,1),'pcb':(.035,.19,.105,1),'motor_base':(.08,.085,.095,1),'motor_bell':(.18,.19,.22,1),'metal':(.55,.59,.64,1),'prop':(.18,.2,.23,1),'battery':(.1,.105,.12,1),'receiver':(.06,.065,.075,1),'foam':(.045,.045,.05,1),'spacer':(.8,.81,.77,1),'chip':(.02,.025,.028,1)}
mats={}
for name,col in palette.items():
 m=bpy.data.materials.new(name);m.diffuse_color=col;m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=col;bs.inputs['Roughness'].default_value=.36
 if name in ['metal','motor_bell']:bs.inputs['Metallic'].default_value=.75
 mats[name]=m
objects=[]
for r in json.loads((ROOT/'cad/assembly_components.json').read_text())['components']:
 bpy.ops.wm.stl_import(filepath=str(ROOT/r['mesh']),global_scale=.001)
 o=bpy.context.object;o.name=r['id'];o.data.materials.clear();o.data.materials.append(mats.get(r['material'],mats['metal']));objects.append(o)
 for poly in o.data.polygons:poly.material_index=0
 for k in ['label','source','assumptions','status']:o[k]=r[k]
 for p in o.data.polygons:p.use_smooth=False
 o['units_conversion']='mm to m only; no hardware fit scaling'
world=scene.world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.2,.25,1);world.node_tree.nodes['Background'].inputs[1].default_value=.45
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for name,loc,power,size in [('Key',(.12,.2,.65),80,.5),('Fill',(-.45,.15,.3),45,.4),('Rim',(.1,-.4,.35),65,.35)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;aim(o,(0,0,.01))
bpy.ops.object.camera_add(location=(.46,.57,.45));cam=bpy.context.object;aim(cam,(0,.015,.01));cam.data.type='ORTHO';cam.data.ortho_scale=.64;scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1500;scene.render.resolution_y=1100;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
scene.render.filepath=str(ROOT/'presentation/assembly_review_isometric.png')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'presentation/Drone_Assembly_REVIEW.blend'))
bpy.ops.render.render(write_still=True)
print('Review render and editable Blender checkpoint saved.')
