from pathlib import Path
import json,subprocess,re,concurrent.futures
ROOT=Path(__file__).absolute().parents[1]
exe='C:/Users/micha/Documents/Codex/drone_completion_build_20261008/tools/prusaslicer/PrusaSlicer-2.8.1+win64-202409181359/prusa-slicer-console.exe'
folder=ROOT/'verification/slice_estimates';folder.mkdir(exist_ok=True)
files=sorted((ROOT/'print').glob('NEW_PRINT*.stl'))
def run(path):
 out=folder/(path.stem+'.gcode')
 args=[exe,'--export-gcode','--output',str(out),'--bed-shape','0x0,220x0,220x220,0x220','--center','110,110',
 '--nozzle-diameter','0.4','--layer-height','0.2','--first-layer-height','0.2','--perimeters','4','--top-solid-layers','6','--bottom-solid-layers','6',
 '--fill-density','100%' if 'Ring' in path.stem else '15%','--fill-pattern','rectilinear' if 'Ring' in path.stem else 'gyroid','--filament-density','1.27','--filament-diameter','1.75','--skirts','0',str(path)]
 r=subprocess.run(args,capture_output=True,text=True)
 (folder/(path.stem+'.log')).write_text(r.stdout+'\n'+r.stderr)
 if r.returncode:raise RuntimeError(path.name+':'+r.stderr[-2000:])
 text=out.read_text(errors='replace');row={'file':path.name,'quantity':4 if 'Ring' in path.stem else 1,'mass_g':None}
 for pattern,key in [(r'; filament used \[g\] = ([\d.]+)','mass_g'),(r'; filament used \[mm\] = ([\d.]+)','filament_mm')]:
  m=re.search(pattern,text)
  if m:row[key]=float(m.group(1))
 assert row['mass_g'] is not None,path.name
 return row
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(run,files))
out={'slicer':'PrusaSlicer2.8.1','scope':'Mass estimate only; printer-specific safe G-code is not delivered','settings':{'nozzle_mm':.4,'layer_mm':.2,'walls':4,'top_bottom_layers':6,'infill':'15% gyroid; rings100%','density_g_cm3':1.27,'supports':False,'bed_mm':[220,220]},'parts':rows,'set_mass_g':round(sum(r['mass_g']*r['quantity'] for r in rows),2)}
(ROOT/'verification/accessory_slice_mass.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2),flush=True)
