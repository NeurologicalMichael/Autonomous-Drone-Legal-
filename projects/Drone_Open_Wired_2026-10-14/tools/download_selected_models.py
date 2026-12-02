"""Download manufacturer source geometry/documents. No login, orders or uploads."""
from pathlib import Path
import requests,json,hashlib,zipfile,concurrent.futures
ROOT=Path(__file__).absolute().parents[1]
sources=[
 ('XIAO_ESP32S3_Sense_manufacturer.zip','https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/seeed-studio-xiao-esp32s3-sense-3d_model.zip'),
 ('XIAO_Sense_expansion_top.dxf','https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/XIAO_ESP32S3_ExpBoard_v1.0_top.dxf'),
 ('OV5640_module_dimensions.pdf','https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/new-res/OV5640_Camera_Module_Specification.pdf'),
 ('RUSH_BEC_dimensions.jpg','https://cdn.shopify.com/s/files/1/0628/1320/8746/files/2_d0fd5a82-5933-48f7-ac87-05eeb1abbb5d.jpg?v=1765878058'),
 ('RUSH_BEC_reference.jpg','https://cdn.shopify.com/s/files/1/0628/1320/8746/files/01_0ceba937-2e44-4dbd-a3cf-9e07ca69dff9.jpg?v=1766118933'),
 ('XIAO_specifications.html','https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/'),
 ('RUSH_BEC_listing.json','https://rushfpv.net/products/5v2a-step-down-module.json')]
def fetch(pair):
 name,url=pair
 try:
  r=requests.get(url,timeout=30);r.raise_for_status();p=ROOT/'models'/name;p.write_bytes(r.content)
  return {'file':name,'url':url,'bytes':len(r.content),'sha256':hashlib.sha256(r.content).hexdigest(),'date':'2026-10-14','source':'Manufacturer','status':'OK'}
 except Exception as e:return {'file':name,'url':url,'status':'UNAVAILABLE','error':str(e)}
def main():
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:records=list(pool.map(fetch,sources))
 (ROOT/'models/selected_source_downloads.json').write_text(json.dumps(records,indent=2)+'\n')
 zip_path=ROOT/'models/XIAO_ESP32S3_Sense_manufacturer.zip'
 if zip_path.exists():
  target=ROOT/'models/XIAO_manufacturer';target.mkdir(exist_ok=True)
  with zipfile.ZipFile(zip_path) as z:
   assert z.testzip() is None
   for entry in z.infolist():
    if entry.is_dir():continue
    assert (target/entry.filename).resolve().is_relative_to(target.resolve())
    z.extract(entry,target)
  print('XIAO model archive:',z.namelist(),flush=True)
 print(json.dumps(records,indent=2),flush=True)
if __name__=='__main__':main()
