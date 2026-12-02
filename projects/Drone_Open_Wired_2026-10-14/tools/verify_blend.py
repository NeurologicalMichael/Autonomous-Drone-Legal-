import bpy,json,math
from pathlib import Path
ROOT=Path(__file__).absolute().parents[1]
scene=bpy.context.scene
groups=[o for o in scene.objects if o.type=='EMPTY' and o.get('id')]
assert len(groups)==106
assert not any(o.get('id')=='Vented_Removable_Canopy' for o in groups)
assert all(o.get('explosion_factor')==0 for o in groups)
assert all(math.isfinite(v) for o in scene.objects for v in o.matrix_world.to_translation())
for m in bpy.data.materials:
 if m.use_nodes:assert any(l.to_node.type=='OUTPUT_MATERIAL' and l.to_socket.name=='Surface' for l in m.node_tree.links),m.name
out={'reopen':'PASS','logical_component_groups':len(groups),'wire_groups':sum(o.get('kind')=='wire' for o in groups),'guard_removed':True,'assembly_state':'unexploded','materials_connected':'PASS'}
(ROOT/'verification/Blender_reopen_validation.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
