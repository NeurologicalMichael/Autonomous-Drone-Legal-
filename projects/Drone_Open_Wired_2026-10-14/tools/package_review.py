from pathlib import Path
import zipfile,hashlib,json
ROOT=Path(__file__).absolute().parents[1]
out=Path('C:/Users/micha/Downloads/Drone_Assembly_Casing_REVIEW_2026-10-14.zip')
files=['REVIEW_CHECKPOINT.txt','cad/Drone_Assembly_Casing_Engineering.step','cad/assembly_components.json','cad/parametric_part_plan.json','presentation/assembly_review_isometric.png','presentation/Drone_Assembly_REVIEW.blend','verification/review_checkpoint.json']
manifest={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in files}
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for name in files:z.write(ROOT/name,name)
 z.writestr('SHA256.json',json.dumps(manifest,indent=2)+'\n')
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest
print(json.dumps({'file':str(out),'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'CRC':'PASS'},indent=2))
