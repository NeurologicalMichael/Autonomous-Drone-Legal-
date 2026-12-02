"""Copy final compiled bench artifacts and record source/build identity."""
from pathlib import Path
import argparse,hashlib,json,subprocess,shutil,re
ROOT=Path(__file__).absolute().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--build-dir',type=Path,default=ROOT/'firmware/build-arm');parser.add_argument('--build-log',type=Path,required=True)
 args=parser.parse_args();src=ROOT/'firmware/inav';build=args.build_dir.absolute();dest=ROOT/'firmware/builds';dest.mkdir(exist_ok=True)
 log=args.build_log.read_text(encoding='utf8',errors='replace')
 memory={}
 for region in ['FLASH','RAM','CCM']:
  matches=re.findall(r'^\s*'+region+r':\s*(\d+) B',log,re.MULTILINE)
  assert matches,('Missing linker memory evidence',region,args.build_log)
  memory[region]=int(matches[-1])
 stem='inav_9.1.0_LARGERDRONEF405_RevB_BENCH'
 for s,ext in [(build/'inav_9.1.0_LARGERDRONEF405.hex','.hex'),(build/'bin/LARGERDRONEF405.elf','.elf'),(build/'bin/LARGERDRONEF405.elf.map','.map')]:shutil.copy2(s,dest/(stem+ext))
 obj=src/'tools/arm-gnu-toolchain-13.2.rel1/bin/arm-none-eabi-objcopy.exe'
 subprocess.run([str(obj),'-O','binary',str(dest/(stem+'.elf')),str(dest/(stem+'.bin'))],check=True)
 patch=subprocess.run(['git','-C',str(src),'diff','--binary'],capture_output=True,check=True).stdout;(ROOT/'firmware/integration.patch').write_bytes(patch)
 # Git's file inventory avoids costly recursive Windows wildcard traversal.
 names=subprocess.check_output(['git','-C',str(src),'ls-files','--cached','--others','--exclude-standard','src','lib','cmake'],text=True).splitlines()
 sources={name:sha(src/name) for name in names}
 sources['CMakeLists.txt']=sha(src/'CMakeLists.txt')
 sources['SOURCE_REVISION']=sha(src/'SOURCE_REVISION')
 aggregate=hashlib.sha256(json.dumps(sources,sort_keys=True,separators=(',',':')).encode()).hexdigest()
 provenance={'target':'LARGERDRONEF405','revision':'B','date':'2026-10-08','upstream_tag':'9.1.0','upstream_commit':'e519b69b02e27c8bdc03b4a0889f1baaae211a54','bench_lock':True,'flash_base':'0x08000000','flash_used_bytes':memory['FLASH'],'ram_used_bytes':memory['RAM'],'ccm_used_bytes':memory['CCM'],'compiler':'ARM GNU 13.2.Rel1 GCC 13.2.1','cmake':'4.4.4','ninja':'1.13.2','ruby':'3.2.10','source_sha256_aggregate':aggregate,'build_log_sha256':sha(args.build_log),'source_archive_without_git_build':True,'artifacts':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in dest.glob(stem+'*')},'physical_testing':'NOT PERFORMED'}
 (dest/'build_provenance.json').write_text(json.dumps(provenance,indent=2)+'\n');(dest/'source_hashes.json').write_text(json.dumps(sources,indent=2)+'\n');print(provenance)
if __name__=='__main__':main()
