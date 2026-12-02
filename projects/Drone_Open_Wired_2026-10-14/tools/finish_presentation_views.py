import bpy,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).absolute().parents[1];scene=bpy.context.scene;cam=scene.camera
original_location=cam.location.copy();original_rotation=cam.rotation_euler.copy();original_scale=cam.data.ortho_scale
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='AREA',location=(.05,0,-.35));under=bpy.context.object;under.name='Underside inspection fill';under.data.energy=6;under.data.shape='DISK';under.data.size=.45;aim(under,(0,0,0))
cam.location=(0,.00001,-.75);aim(cam,(0,0,.02))
scene.render.filepath=str(ROOT/'presentation/05_Bottom.png');bpy.ops.render.render(write_still=True);under.hide_render=True
parents=[o for o in scene.objects if o.type=='EMPTY' and o.get('id')]
for p in parents:
 for fc in p.animation_data.drivers if p.animation_data else []:fc.mute=True
 p.location=Vector(p['explode_mm'])*.001;p['explosion_factor']=1.
scene.view_layers.update();deps=bpy.context.evaluated_depsgraph_get()
objects=[o.evaluated_get(deps) for o in scene.objects if o.type=='MESH']
points=[o.matrix_world@Vector(v) for o in objects for v in o.bound_box]
lo=Vector(tuple(min(p[k] for p in points) for k in range(3)));hi=Vector(tuple(max(p[k] for p in points) for k in range(3)));target=(lo+hi)/2
cam.location=target+Vector((.62,.85,.65));aim(cam,target)
inv=cam.rotation_euler.to_matrix().transposed();projected=[inv@(p-target) for p in points]
left,right=min(p.x for p in projected),max(p.x for p in projected);bottom,top=min(p.y for p in projected),max(p.y for p in projected)
aspect=scene.render.resolution_x/scene.render.resolution_y
cam.data.ortho_scale=max(right-left,(top-bottom)*aspect)*1.16
cam.location+=cam.rotation_euler.to_matrix()@Vector(((left+right)/2,(bottom+top)/2,0))
scene.view_layers.update()
ndc=[world_to_camera_view(scene,cam,p) for p in points]
framing={'x':[min(p.x for p in ndc),max(p.x for p in ndc)],'y':[min(p.y for p in ndc),max(p.y for p in ndc)]}
assert all(.02<v<.98 for values in framing.values() for v in values),framing
scene.render.filepath=str(ROOT/'presentation/07_Exploded_Uncropped.png');bpy.ops.render.render(write_still=True)
for p in parents:
 p['explosion_factor']=0.;p.location=(0,0,0)
 p.id_properties_ui('explosion_factor').update(min=0.,max=1.)
 for fc in p.animation_data.drivers if p.animation_data else []:fc.mute=False
scene.frame_set(scene.frame_current);scene.view_layers.update()
cam.location=original_location;cam.rotation_euler=original_rotation;cam.data.ortho_scale=original_scale
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'presentation/Drone_Open_Wired.blend'))
(ROOT/'verification/exploded_framing.json').write_text(json.dumps({'all_component_corners_in_frame':True,'normalized_camera_bounds':framing,'underside_lighting_added':True},indent=2)+'\n')
print('Uncropped explosion verified and bottom inspection lighting saved.',framing)
