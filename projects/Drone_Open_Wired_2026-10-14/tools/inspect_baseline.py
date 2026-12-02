"""Read-only audit of the copied drone baseline and selected model downloads."""
from pathlib import Path
import hashlib,json,zipfile,requests,subprocess
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.BRepCheck import BRepCheck_Analyzer

ROOT=Path(__file__).absolute().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def properties(shape):
    box=Bnd_Box();BRepBndLib.Add_s(shape,box)
    p=GProp_GProps();BRepGProp.VolumeProperties_s(shape,p)
    return {'bbox_mm':list(box.Get()),'volume_mm3':p.Mass(),'valid':BRepCheck_Analyzer(shape).IsValid()}
def readstep(path):
    r=STEPControl_Reader();assert r.ReadFile(str(path))==IFSelect_RetDone
    r.TransferRoots();return r.OneShape()
def main():
    base=ROOT/'baseline';files={p.relative_to(base).as_posix():sha(p) for p in base.rglob('*') if p.is_file()}
    f3d=base/'Drone_Modular_175x_Clean_Joints_MASTER.f3d'
    with zipfile.ZipFile(f3d) as z:archive={'files':z.namelist(),'compression_methods':sorted(set(i.compress_type for i in z.infolist()))}
    result=subprocess.run(['C:/Program Files/7-Zip/7z.exe','t','-bd',str(f3d)],capture_output=True,text=True)
    archive['CRC_ok']=result.returncode==0;archive['validator']='7-Zip (Fusion archive uses ZIP Zstandard method 93)'
    (ROOT/'verification/native_archive_test.log').write_text(result.stdout+result.stderr)
    step=base/'mechanical/Drone_Modular_175x_Printable_Joints_MASTER.step'
    s=readstep(step);e=TopExp_Explorer(s,TopAbs_SOLID);solids=[]
    while e.More():solids.append(properties(e.Current()));e.Next()
    report={'baseline_files_sha256':files,'F3D_archive':archive,'frame_STEP':{'file':str(step),'sha256':sha(step),'solids':solids,'assembly':properties(s)},'geometry_authority':'2026-10-08 printable-joint master STEP; F3D is pre-print-repair native archive retained unchanged','hardware_authority':'2026-10-08 RevB exact BOM, populated controller STEP, locked mounting interfaces and source dimensions','camera_compute':'User authorized selection of inexpensive compatible camera/compute on 2026-10-14','Fusion_blocker':'Startup account prompt resolved by user on 2026-10-14','modifications_to_originals':'NONE'}
    (ROOT/'verification/baseline_inspection.json').write_text(json.dumps(report,indent=2)+'\n')
    downloads=[
      ('Pololu_D24V5Fx.step','https://www.pololu.com/file/0J1499/d24v5fx-step-down-voltage-regulator.step'),
      ('Pololu_D24V5Fx_dimensions.pdf','https://www.pololu.com/file/0J1498/d24v5fx-step-down-voltage-regulator-dimensions.pdf'),
      ('Happymodel_EX1404.jpg','https://www.happymodel.cn/wp-content/uploads/2021/01/EX1404.jpg'),
      ('Happymodel_EX1404_reference.jpg','https://www.happymodel.cn/wp-content/uploads/2021/01/6-2-1000x500.jpg')]
    records=[]
    for name,url in downloads:
      try:
        reply=requests.get(url,timeout=25);reply.raise_for_status();p=ROOT/'models'/name;p.write_bytes(reply.content)
        records.append({'file':name,'url':url,'bytes':len(reply.content),'sha256':sha(p),'date':'2026-10-14','source':'Manufacturer','status':'OK'})
      except Exception as err:records.append({'file':name,'url':url,'status':'UNAVAILABLE','error':str(err)})
    (ROOT/'models/source_downloads.json').write_text(json.dumps(records,indent=2)+'\n')
    print(json.dumps({'frame':properties(s),'solids':len(solids),'native_archive_CRC_ok':archive['CRC_ok'],'downloaded_models':records},indent=2),flush=True)
if __name__=='__main__':main()
