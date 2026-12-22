"""Prepare every source delta before writing main; preserve others via text three-way merge."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import winreg

root=Path(r'D:\X3PrestigeMerge_Handbook_20261120\ready-runtime-2010');main=Path(r'C:\x3-project');wt=Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
baseline=json.loads((root/'file-baseline.json').read_text(encoding='utf-8'))
assert subprocess.check_output(['git','-c','lfs.storage=D:/x3-lfs-cardbook-20261120','-C',str(main),'rev-parse','HEAD'])==(root/'head-original.bin').read_bytes()
paths=subprocess.check_output(['git','-C',str(wt),'diff','--name-only','a176f65a7e757c2acc59253c0553190a7f8fa181','HEAD']).decode().splitlines()
paths=[p for p in paths if p.endswith(('.cs','.cs.meta','.proto','.prefab')) and not p.startswith('server/Tests/')]
allowed=set(json.loads((root.parent/'df/stage-receipt.json').read_text(encoding='utf-8'))['net_feature_files']) | {'client/Assets/Scripts/UI/CardBook/UICardBookEntrance.cs','client/Assets/Scripts/UI/CardBook/CardGroupItem.cs','client/Assets/Scripts/UI/CardBook/UICardBook.cs','client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs','client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab'}
paths=[p for p in paths if p in allowed]
prepared={};conflicts=[]
for rel in paths:
    assert rel in baseline, 'Missing backup: '+rel
    live=main/rel;item=baseline[rel]
    assert live.exists()==item['exists']
    if live.exists(): assert hashlib.sha256(live.read_bytes()).hexdigest()==item['sha256'],rel
    ours=subprocess.check_output(['git','-C',str(wt),'show','HEAD:'+rel])
    base=subprocess.run(['git','-C',str(wt),'show','a176f65a7e757c2acc59253c0553190a7f8fa181:'+rel],capture_output=True)
    if not live.exists():
        assert base.returncode!=0,rel
        result=ours
    else:
        assert base.returncode==0,rel
        tmp=root/'merge'/rel;tmp.parent.mkdir(parents=True,exist_ok=True)
        for suffix,data in [('live',live.read_bytes()),('base',base.stdout),('new',ours)]: Path(str(tmp)+'.'+suffix).write_bytes(data.replace(b'\r\n',b'\n'))
        merge=subprocess.run(['git','merge-file','-p',str(tmp)+'.live',str(tmp)+'.base',str(tmp)+'.new'],capture_output=True)
        if merge.returncode: conflicts.append(rel);continue
        result=merge.stdout
        if b'\r\n' in live.read_bytes(): result=result.replace(b'\n',b'\r\n')
    dest=root/'overlay'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(result)
    prepared[rel]={'sha256':hashlib.sha256(result).hexdigest(),'size':len(result)}
(root/'source-overlay-plan.json').write_text(json.dumps({'prepared':prepared,'conflicts':conflicts},ensure_ascii=False,indent=2),encoding='utf-8')
assert not conflicts,conflicts
# PlayerPrefs full registry backup stays private. Store exact value types; no values printed.
keypath=r'Software\Unity\UnityEditor\hyperion\TavernLegend'
items=[]
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,keypath) as key:
    index=0
    while True:
        try: name,value,kind=winreg.EnumValue(key,index)
        except OSError: break
        items.append({'name':name,'value':list(value) if isinstance(value,bytes) else value,'type':kind});index+=1
if not (root/'prefs-registry-private.json').exists():
    (root/'prefs-registry-private.json').write_text(json.dumps({'key':keypath,'items':items},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'source_files_prepared':len(prepared),'conflicts':conflicts,'prefs_keys_saved':len(items),'main_sources_written':False}))
