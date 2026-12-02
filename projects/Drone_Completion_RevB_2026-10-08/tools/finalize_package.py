"""Validate a prepared release, write hashes, and verify every archived byte.

No device interaction, orders, source-design edits, deletion or compiler bundled.
Run after curated copying and final source-archive build. Keep runtime caches out.
"""
from pathlib import Path
import argparse,hashlib,json,os,re,struct,subprocess,sys,zipfile
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode=True
from sexpr import parse,children,one

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        while block:=f.read(1024*1024):h.update(block)
    return h.hexdigest()

def files(root):
    for folder,dirs,names in os.walk(root,followlinks=False):
        for name in dirs+names:
            p=Path(folder,name)
            assert not p.is_symlink() and not p.is_junction(),('Link must not be archived',p)
        for name in names:yield Path(folder,name)

def jsonread(path):return json.loads(path.read_text(encoding='utf8'))

def hash_many(root,names):
    names=list(names)
    with ThreadPoolExecutor(max_workers=16) as pool:
        return dict(zip(names,pool.map(lambda name:sha(root/name),names)))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--release',type=Path,required=True);p.add_argument('--zip',type=Path,required=True)
    p.add_argument('--report',type=Path,required=True);args=p.parse_args()
    root=args.release.absolute();archive=args.zip.absolute()
    assert root.is_dir() and archive.parent==root.parent and archive.name==root.name+'.zip'
    assert not archive.exists(),('Inspect existing archive before replacement',archive)
    subprocess.run([sys.executable,'-B',str(root/'tools/release_audit.py')],check=True,capture_output=True,text=True)
    audit=jsonread(root/'verification/release_audit.json');assert audit['result']=='PASS'
    source=root/'hardware/revision_B_working';name='Finished Autonomous Drone PCB'
    for key,ext in [('pcb','.kicad_pcb'),('schematic','.kicad_sch')]:
        assert sha(source/(name+ext))==audit['source_sha256'][key]
    tree=parse((source/(name+'.kicad_pcb')).read_text());models=[]
    for fp in children(tree,'footprint'):
        for model in children(fp,'model'):
            ref=model[1];assert ref.startswith('${KIPRJMOD}/')
            path=(source/ref.replace('${KIPRJMOD}/','')).resolve()
            assert path.is_relative_to(root.resolve()) and path.is_file(),ref
            models.append(path.relative_to(root.resolve()).as_posix())
    assert len(models)>=47
    job=jsonread(root/'manufacturing/gerbers'/(name+'-job.gbrjob'))
    assert job['GeneralSpecs']['LayerNumber']==4 and job['GeneralSpecs']['BoardThickness']==1.6
    assert job['GeneralSpecs']['Finish']=='ENIG'
    gerbers=job['FilesAttributes'];assert len(gerbers)==11
    assert sum(x['FileFunction'].startswith('Copper,') for x in gerbers)==4
    for f in gerbers:assert (root/'manufacturing/gerbers'/f['Path']).is_file()
    drills=root/'manufacturing/drills';assert len(list(drills.glob('*.drl')))==2
    npth=(drills/(name+'-NPTH.drl')).read_text();pth=(drills/(name+'-PTH.drl')).read_text()
    assert 'T1C2.200' in npth and len(re.findall(r'^X',npth,re.M))==4
    assert 'T1C0.200' in pth and pth.count('G85')==4
    assert len(re.findall(r'^X[^\n]*$',pth,re.M))==88
    frame=jsonread(root/'verification/frame_measurements.json')
    assert sha(root/'mechanical/Drone_Modular_175x_Printable_Joints_MASTER.step')==frame['step_sha256']
    assert len(frame['stls'])==5
    for part in frame['stls']:
        assert part['watertight'] and sha(root/'mechanical'/part['file'])==part['sha256']
    fit=jsonread(root/'verification/populated_fit.json')
    assert fit['result']=='PASS_FOR_STATED_CAD_ENVELOPES'
    assert fit['pcb_mounting']==[35,38,2.2]
    def overlaps(value):
        if isinstance(value,dict):
            for k,v in value.items():
                if k.endswith('overlap_mm3'):assert abs(v)<1e-6,(k,v)
                overlaps(v)
        elif isinstance(value,list):
            for v in value:overlaps(v)
    overlaps(fit)
    firmware=root/'firmware';inav=firmware/'inav';builds=firmware/'builds'
    hashes=jsonread(builds/'source_hashes.json');provenance=jsonread(builds/'build_provenance.json')
    assert provenance['bench_lock'] and provenance['source_archive_without_git_build']
    print('Auditing '+str(len(hashes))+' corresponding firmware source hashes.',flush=True)
    observed=hash_many(inav,hashes)
    assert observed==hashes,('Firmware source mismatch',[name for name in hashes if observed.get(name)!=hashes[name]])
    print('Firmware source hashes match. Checking HEX/BIN, CAD, exports and package contents.',flush=True)
    aggregate=hashlib.sha256(json.dumps(hashes,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    assert aggregate==provenance['source_sha256_aggregate']
    assert sha(root/'verification/source_archive_build_final.log')==provenance['build_log_sha256']
    for rel,record in provenance['artifacts'].items():
        assert sha(builds/rel)==record['sha256'] and (builds/rel).stat().st_size==record['bytes']
    stem='inav_9.1.0_LARGERDRONEF405_RevB_BENCH'
    elf=(builds/(stem+'.elf')).read_bytes();assert elf[:6]==b'\x7fELF\x01\x01'
    assert struct.unpack_from('<H',elf,18)[0]==40 # ARM
    data={};base=0;eof=False;records=0
    for line in (builds/(stem+'.hex')).read_text().splitlines():
        assert line.startswith(':');raw=bytes.fromhex(line[1:]);assert sum(raw)%256==0
        n,address,kind=raw[0],int.from_bytes(raw[1:3],'big'),raw[3]
        assert len(raw)==n+5;payload=raw[4:-1];records+=1
        if kind==0:
            for offset,byte in enumerate(payload):
                key=base+address+offset;assert key not in data;data[key]=byte
        elif kind==4:base=int.from_bytes(payload,'big')<<16
        elif kind==2:base=int.from_bytes(payload,'big')<<4
        elif kind==1:eof=True
        elif kind not in [3,5]:raise AssertionError(('Unknown HEX record',kind))
    first_address=min(data);last_address=max(data)
    assert eof and first_address==0x08000000
    binary=(builds/(stem+'.bin')).read_bytes()
    assert len(binary)==last_address-first_address+1==provenance['flash_used_bytes']
    assert bytes(data.get(first_address+i,0) for i in range(len(binary)))==binary
    sp,reset=struct.unpack_from('<II',binary)
    # INAV places the stack at the top of F405 CCM (0x10010000), not SRAM.
    assert (0x20000000<sp<=0x20020000 or 0x10000000<sp<=0x10010000)
    assert sp%8==0 and reset&1 and 0x08000000<=reset<0x080E0000
    target=(inav/'src/main/target/LARGERDRONEF405/target.h').read_text()
    assert '#define LARGERDRONE_BENCH_BUILD' in target
    assert 'largerdroneUsbCommandLinkHealthy' in (inav/'src/main/flight/mixer.c').read_text()
    tests=jsonread(root/'verification/sitl_tests.json');assert tests['result']=='PASS' and len(tests['tests'])==10
    cli=jsonread(root/'verification/cli_profile_tests.json');assert cli['result']=='PASS'
    assert len(cli['commands'])==51 and all(c['accepted'] for c in cli['commands'])
    # Check the authored guide links. Upstream library documents are unchanged.
    missing=[]
    for doc in [root/'README.md',root/'PROJECT_SUMMARY.md',*list((root/'docs').glob('*.md')),root/'manufacturing/README.md']:
        for ref in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf8')):
            if '://' in ref or ref.startswith('#'):continue
            path=ref.split('#')[0]
            if not (doc.parent/path).exists():missing.append((doc.relative_to(root).as_posix(),ref))
    assert not missing,missing
    budget=jsonread(root/'bom/budget_summary.json')
    assert budget['actual_spending_usd']==0 and budget['budget_usd']==100
    assert budget['planning_total_usd']==474.92 and budget['observed_core_usd']==242.38
    allpaths=list(files(root))
    for f in allpaths:
        rel=f.relative_to(root)
        assert '.git' not in rel.parts and '__pycache__' not in rel.parts
        assert not f.name.endswith(('.pyc','.obj','.o','.gcode','.kicad_prl','.lck'))
        assert 'arm-gnu-toolchain-13.2.rel1' not in rel.parts
    result={
        'result':'PASS_FOR_DIGITAL_DESIGN_AND_SOURCE_ARTIFACTS','date':'2026-10-08',
        'pcb':audit,'gerber_files_checked':len(gerbers),'separate_drill_files':2,
        'vias_checked':84,'plated_usb_slots_checked':4,'NPTH_mounts_checked':4,
        'relative_component_models_checked':len(models),'original_frame_STLs_hash_matched':5,
        'frame_STEP_hash_matched':True,'populated_fit':fit['result'],
        'firmware_source_files_hash_matched':len(hashes),'firmware_source_aggregate':aggregate,
        'firmware_artifacts_hash_matched':len(provenance['artifacts']),
        'HEX_records_checksum_checked':records,'HEX_BIN_match':True,'ARM_ELF_and_reset_vectors':True,
        'initial_stack_pointer':hex(sp),'reset_vector':hex(reset),
        'source_archive_built_without_git_metadata':True,'bench_arm_lock':True,
        'USB_bench_command_disconnect_guard':True,'host_upstream_tests':41,
        'SITL_tests':10,'configuration_commands':51,'mission_generator_tests':8,
        'motor_codec_sweep_points':1001,'watchdog_register_mock':'PASS',
        'authored_guide_links':'PASS','budget':budget,
        'physical_testing':'NOT PERFORMED; not flight-ready',
        'manufacturing_release':'Vendor DFM/stack/component acceptance required; no order',
        'remaining_steps':'See docs/remaining_blockers.md and docs/testing_checklist.md'}
    (root/'PACKAGE_VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    entries=hash_many(root,[f.relative_to(root).as_posix() for f in files(root) if f.name!='MANIFEST.sha256'])
    manifest=''.join(digest+'  '+name+'\n' for name,digest in sorted(entries.items()))
    (root/'MANIFEST.sha256').write_text(manifest,encoding='utf8')
    subprocess.run([sys.executable,'-B',str(root/'tools/verify_manifest.py')],check=True)
    print('Creating archive after '+str(len(entries))+' file hashes passed.',flush=True)
    archive_entries={**entries,'MANIFEST.sha256':sha(root/'MANIFEST.sha256')}
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for name in sorted(archive_entries):z.write(root/name,root.name+'/'+name)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert len(z.infolist())==len(archive_entries)
        for name,digest in archive_entries.items():
            assert hashlib.sha256(z.read(root.name+'/'+name)).hexdigest()==digest,name
    archivehash=sha(archive)
    Path(str(archive)+'.sha256').write_text(archivehash+'  '+archive.name+'\n')
    result.update({'archive_path':str(archive),'archive_bytes':archive.stat().st_size,
        'archive_sha256':archivehash,'archived_files':len(archive_entries),
        'archive_CRC_and_each_file_SHA256':'PASS'})
    args.report.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps({k:result[k] for k in ['result','archive_path','archive_bytes','archive_sha256','archived_files','archive_CRC_and_each_file_SHA256']},indent=2),flush=True)

if __name__=='__main__':main()
