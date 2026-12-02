"""Build supplied, arming-locked INAV target. Never flashes or arms hardware."""
from pathlib import Path
import argparse,subprocess,os,shutil,sys
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cmake',default='cmake');p.add_argument('--ninja',default='ninja');p.add_argument('--ruby',default='ruby');p.add_argument('--root',type=Path,default=Path(__file__).absolute().parents[1]);p.add_argument('--build-dir',type=Path);a=p.parse_args()
 root=a.root.absolute();src=root/'firmware/inav';build=a.build_dir.absolute() if a.build_dir else root/'firmware/build-arm'
 header=(src/'src/main/target/LARGERDRONEF405/target.h').read_text()
 if '#define LARGERDRONE_BENCH_BUILD' not in header:raise SystemExit('Bench guard missing; this helper only builds the locked bench target.')
 def locate(name):
  value=shutil.which(name) or (str(Path(name).absolute()) if Path(name).is_file() else None)
  if not value:raise SystemExit('Required tool unavailable: '+name)
  return str(Path(value).absolute())
 cmake,ninja,ruby=map(locate,[a.cmake,a.ninja,a.ruby]);env=os.environ.copy()
 arm=src/'tools/arm-gnu-toolchain-13.2.rel1/bin';suffix='.exe' if os.name=='nt' else ''
 gcc=arm/('arm-none-eabi-gcc'+suffix)
 if os.name=='nt' and not gcc.is_file():raise SystemExit('Install ARM GNU 13.2.Rel1 into firmware/inav/tools/arm-gnu-toolchain-13.2.rel1, as documented.')
 if gcc.is_file():env['PATH']=str(arm)+os.pathsep+env['PATH']
 env['PATH']=str(Path(ruby).parent)+os.pathsep+env['PATH']
 cmd=[cmake,'-S',str(src),'-B',str(build),'-G','Ninja','-DCMAKE_POLICY_VERSION_MINIMUM=3.5','-DCMAKE_MAKE_PROGRAM='+ninja,'-DRUBY_EXECUTABLE='+ruby]
 if gcc.is_file():cmd.append('-Dgcc:FILEPATH='+str(gcc))
 subprocess.run(cmd,env=env,check=True)
 subprocess.run([cmake,'--build',str(build),'--target','LARGERDRONEF405','--parallel','6'],env=env,check=True)
 dest=root/'firmware/builds';dest.mkdir(exist_ok=True);stem='inav_9.1.0_LARGERDRONEF405_RevB_BENCH'
 for source,extension in [(build/'inav_9.1.0_LARGERDRONEF405.hex','.hex'),(build/'bin/LARGERDRONEF405.elf','.elf'),(build/'bin/LARGERDRONEF405.elf.map','.map')]:shutil.copy2(source,dest/(stem+extension))
 objcopy=str(arm/('arm-none-eabi-objcopy'+suffix)) if arm.is_dir() else locate('arm-none-eabi-objcopy')
 subprocess.run([objcopy,'-O','binary',str(dest/(stem+'.elf')),str(dest/(stem+'.bin'))],check=True)
 print('BENCH build exported. Never arms or flashes. Regenerate hashes/provenance for changed source/artifacts.')
if __name__=='__main__':main()
