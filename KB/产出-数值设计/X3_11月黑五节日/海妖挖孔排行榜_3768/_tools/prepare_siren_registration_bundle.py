"""Prepare seven-key registration delta + exclusive-create media installer; never applies it."""
import argparse
import difflib
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):
    with p.open('r',encoding='utf-8',newline='') as f:return f.read()
def path_maps(text):
    before,after=text.split('    values:',1)
    keys=re.findall(r'^    - (DK_\S+)\s*$',before,re.M)
    entries=re.findall(r'^    - key: (DK_\S+)\r?\n      objPath: (.+?)(?:\r?\n|$)',after,re.M)
    assert keys==[k for k,_ in entries] and len(keys)==len(set(keys))
    return keys,dict(entries)
def block_for(text,key):
    lines=text.splitlines();i=lines.index('  - key: '+key)
    j=next((n for n in range(i+1,len(lines)) if lines[n].startswith('  - key: ')),len(lines))
    block=lines[i:j]
    while block and not block[-1]:block.pop()
    assert len(block)==5,('Unexpected Display entry',key)
    return block


APPLY_TOOL=r'''"""Dry-run default. --apply is for the root-controlled QA window only."""
import argparse,hashlib,json,shutil,subprocess
from pathlib import Path
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args()
 m=json.loads(a.manifest.read_text(encoding='utf-8'));target=Path(m['target_repo']);source=Path(m['source_repo'])
 rev=subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip();assert rev==m['source_ref'],'Source HEAD changed: regenerate bundle'
 for x in m['source_files']:
  assert sha(Path(x['path']))==x['sha256'],('Source changed',x['path'])
 for x in m['registration_files']:
  assert sha(target/x['path'])==x['before_sha256'],('Target registration changed: regenerate bundle',x['path'])
 for x in m['preserve_only_files']:
  assert sha(target/x['path'])==x['sha256'],('Protected puzzle/Memory content changed: regenerate snapshot',x['path'])
 for x in m['protected_model_dependencies']:
  assert sha(Path(x['path']))==x['sha256'],('Model dependency changed since closure audit',x['path'])
 for x in m['copy_files']+m['protected_model_files']:
  dest=target/x['path']
  if dest.exists():assert sha(dest)==x['sha256'],('Same-name target differs: DO NOT OVERWRITE',str(dest))
  else:assert x.get('payload') and sha(Path(x['payload']))==x['sha256'],('Missing verified payload',x['path'])
 result=subprocess.run(['git','-C',str(target),'apply','--check',m['patch']],capture_output=True,text=True)
 assert result.returncode==0,result.stdout+result.stderr
 print('PREFLIGHT PASS: 7 registration files, exact source SHA, no differing target media; Unity/runtime untouched')
 if not a.apply:return
 # Write new .meta first, and use exclusive create: an unexpected same-name file is never overwritten.
 for x in sorted(m['copy_files'],key=lambda x:(not x['path'].endswith('.meta'),x['path'])):
  dest=target/x['path']
  if dest.exists():assert sha(dest)==x['sha256'];continue
  dest.parent.mkdir(parents=True,exist_ok=True)
  with Path(x['payload']).open('rb') as src,dest.open('xb') as dst:shutil.copyfileobj(src,dst,1024*1024)
  assert sha(dest)==x['sha256']
 for x in m['registration_files']:assert sha(target/x['path'])==x['before_sha256'],'Concurrent registration change; stop before patch'
 subprocess.run(['git','-C',str(target),'apply',m['patch']],check=True)
 for x in m['registration_files']:assert sha(target/x['path'])==x['after_sha256']
 for x in m['copy_files']:assert sha(target/x['path'])==x['sha256']
 for x in m['preserve_only_files']:assert sha(target/x['path'])==x['sha256'],'Protected puzzle content changed'
 for x in m['protected_model_dependencies']:assert sha(Path(x['path']))==x['sha256'],'Model dependency changed'
 print('APPLIED: only specified new media and seven-file DK delta; runtime verification still required')
if __name__=='__main__':main()
'''


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--target',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--model-closure',type=Path,required=True)
    a=ap.parse_args();repo=a.repo.resolve();target=a.target.resolve();out=a.out.resolve()
    assert out.drive.upper()=='D:' and not out.exists()
    rev=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()
    groups={'Video':[f'DK_video_siren_gold_tiamat_coronation_{i}' for i in range(5)],'Role':['DK_Img_C_H_40020203'],'MechaModel':['DK_Mecha_SeaDragon3']}
    old={};new={};sources={};bindings=[];copies=[];models=[];preservation={};insertions=[]
    def source_file(p,as_text=True):
        path=repo/p;assert path.is_file(),str(path)
        sources[str(path)]={'path':str(path),'sha256':sha(path),'bytes':path.stat().st_size}
        return read(path) if as_text else None
    for ns,wanted in groups.items():
        disp=f'client/Assets/Editor/Config/DisplayKey/Display_{ns}.asset';paths=f'client/Assets/Res/Config/DisplayKey/Path_{ns}.asset'
        source_disp=source_file(disp);source_paths=source_file(paths);source_keys,source_map=path_maps(source_paths)
        for rel in (disp,paths):old[rel]=read(target/rel);new[rel]=old[rel]
        target_keys,target_map=path_maps(old[paths]);old_map=dict(target_map)
        tokens=[(v,False) for v in old[paths].splitlines(keepends=True)]
        for dk in wanted:
            bare=dk[3:];block=block_for(source_disp,bare)
            typ=next(v.split(': ',1)[1] for v in block if v.startswith('    type: '));assert typ==ns
            guid=next(v.split(': ',1)[1] for v in block if v.startswith('    guid: '));assert re.fullmatch('[a-f0-9]{32}',guid)
            assert block[-1]=='    exportCode: 0'
            obj=source_map[dk];rel='client/'+obj
            asset_pair=[]
            for p in (rel,rel+'.meta'):
                actual=repo/p
                if actual.is_file():
                    source_file(p,False);digest=sha(actual);size=actual.stat().st_size;origin=str(actual)
                else:
                    raw=subprocess.check_output(['git','-C',str(repo),'show',rev+':'+p]);assert not raw.startswith(b'version https://git-lfs'),('Unmaterialized LFS source',p)
                    digest=hashlib.sha256(raw).hexdigest();size=len(raw);origin='git:'+rev+':'+p
                dest=target/p
                if dest.exists():assert dest.is_file() and sha(dest)==digest,('Same-name target differs: stop, never overwrite',str(dest))
                asset_pair.append({'path':p,'source':origin,'sha256':digest,'bytes':size,'target_state':'same' if dest.exists() else 'missing'})
            meta_source=repo/(rel+'.meta')
            meta=meta_source.read_bytes() if meta_source.is_file() else subprocess.check_output(['git','-C',str(repo),'show',rev+':'+rel+'.meta'])
            assert re.search(rb'^guid: ([a-f0-9]{32})',meta,re.M)[1].decode()==guid
            (models if ns=='MechaModel' else copies).extend(asset_pair)
            if re.search(r'^  - key: '+re.escape(bare)+r'\s*$',new[disp],re.M):
                assert block_for(new[disp],bare)==block,('Existing target Display differs',dk)
            else:
                eol='\r\n' if '\r\n' in new[disp] else '\n';assert new[disp].endswith('\n')
                new[disp]+=eol.join(block)+eol
            if dk in target_map:assert target_map[dk]==obj,('Existing target Path differs',dk)
            else:
                anchor=next((k for k in reversed(source_keys[:source_keys.index(dk)]) if k in target_map),None)
                assert anchor,('No shared predecessor; manual scope decision required',dk)
                eol='\r\n' if '\r\n' in old[paths] else '\n'
                ki=next(i for i,(line,_) in enumerate(tokens) if line.strip()=='- '+anchor)
                tokens.insert(ki+1,('    - '+dk+eol,True))
                vi=next(i for i,(line,_) in enumerate(tokens) if line.strip()=='- key: '+anchor)
                assert tokens[vi+1][0].strip().startswith('objPath:')
                tokens[vi+2:vi+2]=[('    - key: '+dk+eol,True),('      objPath: '+obj+eol,True)]
                target_map[dk]=obj;insertions.append({'dk':dk,'path_anchor':anchor})
            bindings.append({'dk':dk,'type_from_source':typ,'source_guid':guid,'path':obj})
        new[paths]=''.join(line for line,_ in tokens)
        assert ''.join(line for line,added in tokens if not added)==old[paths],'Old Path bytes/order changed'
        assert new[disp].startswith(old[disp]),'Old Display bytes changed'
        after_keys,after_map=path_maps(new[paths]);assert all(after_map[k]==v for k,v in old_map.items())
        assert set(after_map)-set(old_map)==set(groups[ns])-set(old_map)
        preservation[ns]={'all_old_path_bytes_order_preserved':True,'all_old_key_paths_preserved':True,'old_count':len(old_map),'new_count':len(after_map),'preexisting_111_paths':{k:v for k,v in old_map.items() if '111' in k}}
    info='client/Assets/Editor/Config/tableResInfo.txt';official=source_file(info).splitlines();old[info]=read(target/info);new[info]=old[info]
    official_lines=[]
    for dk in [key for keys in groups.values() for key in keys]:
        assert official.count(dk)==1,('Not a unique official exported DK',dk)
        official_lines.append(dk)
        if dk not in new[info].splitlines():
            eol='\r\n' if '\r\n' in new[info] else '\n';assert new[info].endswith('\n');new[info]+=dk+eol
    assert new[info].startswith(old[info])
    out.mkdir(parents=True)
    for x in copies:
        if x['target_state']=='same':continue
        dest=out/'payload'/x['path'];dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(x['source'],dest);assert sha(dest)==x['sha256'];x['payload']=str(dest)
    for x in models:assert x['target_state']=='same','Do not fabricate model fallback'
    patch=[];files=[]
    for rel in old:
        if old[rel]==new[rel]:continue
        patch.append('diff --git a/'+rel+' b/'+rel+'\n')
        patch.extend(difflib.unified_diff(old[rel].splitlines(keepends=True),new[rel].splitlines(keepends=True),fromfile='a/'+rel,tofile='b/'+rel))
        files.append({'path':rel,'before_sha256':hashlib.sha256(old[rel].encode()).hexdigest(),'after_sha256':hashlib.sha256(new[rel].encode()).hexdigest()})
    assert len(files)==7,('Expected seven changed registration files',len(files))
    patchfile=out/'siren-seven-keys-only.patch';patchfile.write_bytes(''.join(patch).encode())
    result=subprocess.run(['git','-C',str(target),'apply','--check',str(patchfile)],capture_output=True,text=True)
    (out/'git-apply-check.log').write_text(result.stdout+result.stderr,encoding='utf-8');assert result.returncode==0,result.stderr
    for rel in old:assert read(target/rel)==old[rel],('Concurrent target update; regenerate',rel)
    preserve_paths=['client/Assets/Editor/Config/DisplayKey/Display_Memory.asset','client/Assets/Res/Config/DisplayKey/Path_Memory.asset']
    preserve_paths += [f'client/Assets/Res/Video/Memory/video_memorial_card_111_face{i}.mp4{ext}' for i in (1,2) for ext in ('','.meta')]
    preserve_only=[]
    for rel in preserve_paths:
        p=target/rel;assert p.is_file(),('Expected protected puzzle file missing',rel)
        preserve_only.append({'path':rel,'sha256':sha(p),'bytes':p.stat().st_size})
    closure=json.loads(a.model_closure.read_text(encoding='utf-8'))
    assert Path(closure['target_root']).resolve()==target and closure['source_ref']==rev
    dependencies=[]
    for record in closure['records']:
        assert record['target_status'] not in ('missing','lfs_pointer')
        p=Path(record['target_actual_path']);assert sha(p)==record['target_sha256'],('Stale model closure',str(p))
        dependencies.append({'path':str(p),'sha256':record['target_sha256'],'source_relative':record['path']})
    manifest={'source_repo':str(repo),'source_ref':rev,'target_repo':str(target),'source_files':list(sources.values()),'registration_files':files,'copy_files':copies,'protected_model_files':models,'protected_model_dependencies':dependencies,'model_closure_manifest':str(a.model_closure.resolve()),'preserve_only_files':preserve_only,'bindings':bindings,'path_insertions':insertions,'preservation':preservation,'official_whitelist_lines':official_lines,'patch':str(patchfile),'git_apply_check_exit':result.returncode,'target_modified':False,'runtime_tested':False,'shared_material_policy':'preserve all twelve target shared materials; no model closure payload applied'}
    (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (out/'official-seven-dk-lines.txt').write_text('\n'.join(official_lines)+'\n',encoding='utf-8')
    (out/'apply_registration_bundle.py').write_text(APPLY_TOOL,encoding='utf-8')
    check=subprocess.run(['python',str(out/'apply_registration_bundle.py'),'--manifest',str(out/'manifest.json')],capture_output=True,text=True,encoding='utf-8')
    (out/'fresh-dry-run.log').write_text(check.stdout+check.stderr,encoding='utf-8');assert check.returncode==0,check.stderr
    print(json.dumps({'out':str(out),'registration_files':len(files),'keys':len(bindings),'media_files_to_copy':sum(x['target_state']=='missing' for x in copies),'apply_check_exit':result.returncode,'fresh_dry_run_exit':check.returncode,'preservation':preservation,'target_modified':False},ensure_ascii=False))


if __name__=='__main__':main()
