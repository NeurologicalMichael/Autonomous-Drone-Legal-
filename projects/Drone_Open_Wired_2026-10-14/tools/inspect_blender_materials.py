import bpy,json
from pathlib import Path
ROOT=Path(__file__).absolute().parents[1]
data={'materials':[],'lights':[],'view':bpy.context.scene.view_settings.view_transform,'exposure':bpy.context.scene.view_settings.exposure}
for m in bpy.data.materials:
 if m.use_nodes:
  bs=m.node_tree.nodes.get('Principled BSDF')
  data['materials'].append({'name':m.name,'base':list(bs.inputs['Base Color'].default_value) if bs else None})
for o in bpy.context.scene.objects:
 if o.type=='LIGHT':data['lights'].append({'name':o.name,'power':o.data.energy,'normalize':getattr(o.data,'normalize',None)})
 if o.type=='MESH' and o.name in ['Center_Body','Electronics_Carrier','Battery']:data[o.name]=[m.name for m in o.data.materials]
(ROOT/'verification/previous_material_audit.json').write_text(json.dumps(data,indent=2))
