"""Prepare, never apply, the single SeaDragon3 registration delta against an explicit target."""
import argparse
import difflib
import hashlib
import json
import re
import subprocess
from pathlib import Path


def sha(data):return hashlib.sha256(data).hexdigest()
def read(path):
    with path.open('r',encoding='utf-8',newline='') as f:return f.read()


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--repo',type=Path,required=True)
    ap.add_argument('--target',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args(); out=a.out.resolve()
    assert out.drive.upper()=='D:' and not out.exists()
    dk='DK_Mecha_SeaDragon3'; key='Mecha_SeaDragon3'
    disp='client/Assets/Editor/Config/DisplayKey/Display_MechaModel.asset'
    path='client/Assets/Res/Config/DisplayKey/Path_MechaModel.asset'
    info='client/Assets/Editor/Config/tableResInfo.txt'
    prefab='client/Assets/Res/Unit/WorldMap/Kraken/SeaDragon3/Mecha_SeaDragon3.prefab'
    source_display=read(a.repo/disp).splitlines()
    start=source_display.index('  - key: '+key)
    end=next((i for i in range(start+1,len(source_display)) if source_display[i].startswith('  - key: ')),len(source_display))
    block=source_display[start:end]
    while block and not block[-1]:block.pop()
    assert len(block)==5 and block[1]=='    type: MechaModel' and block[-1]=='    exportCode: 0'
    guid=next(v.split(': ',1)[1] for v in block if v.startswith('    guid: '))
    actual_meta=read(a.target/(prefab+'.meta'))
    assert re.search(r'^guid: (\w+)',actual_meta,re.M)[1]==guid
    source_path=read(a.repo/path)
    obj=re.search(r'^    - key: '+dk+r'\n      objPath: (.+)$',source_path,re.M)[1]
    assert 'client/'+obj==prefab and (a.target/prefab).is_file()
    old={rel:read(a.target/rel) for rel in (disp,path,info)}; new=dict(old)
    assert key not in old[disp] and dk not in old[path],'Target already has key; re-evaluate instead of duplicating'
    eol='\r\n' if '\r\n' in old[disp] else '\n'
    assert old[disp].endswith('\n')
    new[disp]=old[disp]+eol.join(block)+eol
    lines=old[path].splitlines(keepends=True)
    eol='\r\n' if '\r\n' in old[path] else '\n'
    anchor='DK_Mecha_SeaDragon2'
    ki=next(i for i,v in enumerate(lines) if v.strip()=='- '+anchor)
    lines.insert(ki+1,'    - '+dk+eol)
    vi=next(i for i,v in enumerate(lines) if v.strip()=='- key: '+anchor)
    assert lines[vi+1].strip().startswith('objPath:')
    lines[vi+2:vi+2]=['    - key: '+dk+eol,'      objPath: '+obj+eol]
    new[path]=''.join(lines)
    split=new[path].split('    values:',1)
    keys=re.findall(r'^    - (DK_\S+)\s*$',split[0],re.M)
    values=re.findall(r'^    - key: (DK_\S+)\s*$',split[1],re.M)
    assert keys==values and keys.count(dk)==1
    official=read(a.repo/info).splitlines();assert official.count(dk)==1
    if dk not in old[info].splitlines():
        eol='\r\n' if '\r\n' in old[info] else '\n'
        assert old[info].endswith('\n');new[info]=old[info]+dk+eol
    out.mkdir(parents=True)
    patch=[]
    for rel in old:
        if new[rel]==old[rel]:continue
        patch.append('diff --git a/'+rel+' b/'+rel+'\n')
        patch.extend(difflib.unified_diff(old[rel].splitlines(keepends=True),new[rel].splitlines(keepends=True),fromfile='a/'+rel,tofile='b/'+rel))
    patch_path=out/'model-registration-only.patch';patch_path.write_bytes(''.join(patch).encode())
    # Read-only validation; target Assets are not modified.
    result=subprocess.run(['git','-C',str(a.target),'apply','--check',str(patch_path)],capture_output=True,text=True)
    (out/'git-apply-check.log').write_text(result.stdout+result.stderr,encoding='utf-8')
    for rel in old:assert read(a.target/rel)==old[rel],('Target changed concurrently',rel)
    (out/'official-model-dk-line.txt').write_text(dk+'\n',encoding='utf-8')
    payload={'dk':dk,'type':'MechaModel','prefab':prefab,'prefab_guid':guid,'source_repo':str(a.repo),'target_repo':str(a.target),'source_info_sha256':sha((a.repo/info).read_bytes()),'official_whitelist_delta':'single existing line extracted from official source export; never replace target whole file','target_files':{rel:{'before_sha256':sha(old[rel].encode()),'proposed_sha256':sha(new[rel].encode())} for rel in old},'path_entries_paired':len(keys),'patch':str(patch_path),'git_apply_check_exit':result.returncode,'target_modified':False,'apply_command':['git','-C',str(a.target),'apply',str(patch_path)]}
    (out/'registration-manifest.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(payload,ensure_ascii=False))
    assert result.returncode==0,'Patch check failed; do not apply'


if __name__=='__main__':main()
