"""Fusion engineering operations on a new copy. Units in API are centimeters."""
from pathlib import Path
import adsk.core,adsk.fusion,json,math
ROOT=Path('C:/Users/micha/Documents/Codex/Drone_Assembly_Casing_2026-10-14')
def bbox(body):
    b=body.boundingBox
    return [v*10 for v in [b.minPoint.x,b.minPoint.y,b.minPoint.z,b.maxPoint.x,b.maxPoint.y,b.maxPoint.z]]
def design_of(doc):return adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
def snapshot(design):
    root=design.rootComponent
    return {'document':design.parentDocument.name,'design_type':int(design.designType),
      'timeline_count':design.timeline.count,'parameters':[{'name':p.name,'expression':p.expression,'unit':p.unit} for p in design.userParameters],
      'components':[{'name':c.name,'bodies':[{'name':b.name,'bbox_mm':bbox(b),'volume_mm3':b.volume*1000,'solid':b.isSolid} for b in c.bRepBodies],
                     'sketches':c.sketches.count,'features':c.features.count} for c in design.allComponents]}
def execute(command,app,args):
    if command=='inspect_native':
        doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(ROOT/'baseline/Drone_Modular_175x_Clean_Joints_MASTER.f3d')))
        assert doc
        doc.name='Drone_Assembly_Casing_2026-10-14_WORKING_COPY'
        d=design_of(doc);result=snapshot(d)
        (ROOT/'verification/native_Fusion_inspection.json').write_text(json.dumps(result,indent=2)+'\n')
        assert d.exportManager.execute(d.exportManager.createFusionArchiveExportOptions(str(ROOT/'cad/checkpoint_01_native_copy.f3d'),d.rootComponent))
        return result
    if command=='snapshot':return snapshot(design_of(app.activeDocument))
    raise ValueError('Unsupported task command: '+command)
