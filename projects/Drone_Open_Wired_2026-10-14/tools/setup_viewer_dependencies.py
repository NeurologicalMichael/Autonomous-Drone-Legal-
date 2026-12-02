"""Fetch pinned, integrity-checked public npm distributions for local bundling."""
from pathlib import Path
import requests,tarfile,io,json,hashlib,base64
ROOT=Path(__file__).absolute().parents[1];dest=ROOT/'tools/viewer_build';dest.mkdir(exist_ok=True)
records=[]
for package,where in [('three',dest/'node_modules/three'),('@esbuild/win32-x64',dest/'esbuild')]:
 metadata=requests.get('https://registry.npmjs.org/'+package+'/latest',timeout=30);metadata.raise_for_status();meta=metadata.json()
 blob=requests.get(meta['dist']['tarball'],timeout=45);blob.raise_for_status();raw=blob.content
 algo,expected=meta['dist']['integrity'].split('-',1);assert base64.b64encode(hashlib.new(algo,raw).digest()).decode()==expected
 where.mkdir(parents=True,exist_ok=True)
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as tf:
  for item in tf.getmembers():
   relative=Path(item.name).relative_to('package');target=where/relative
   assert target.resolve().is_relative_to(where.resolve())
   if item.isfile():target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(tf.extractfile(item).read())
 records.append({'name':package,'version':meta['version'],'integrity':meta['dist']['integrity'],'tarball':meta['dist']['tarball']})
(dest/'dependencies.json').write_text(json.dumps(records,indent=2)+'\n')
(ROOT/'licenses').mkdir(exist_ok=True)
(ROOT/'licenses/three-LICENSE.txt').write_bytes((dest/'node_modules/three/LICENSE').read_bytes())
print(json.dumps(records,indent=2))
