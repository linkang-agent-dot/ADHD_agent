from pathlib import Path
import hashlib,json,subprocess,winreg
from prestige_runtime_20261120 import ROOT,MAIN
old=Path(r'D:\X3PrestigeCarryoverRuntime_20261120')
baseline=json.loads((ROOT/'file-baseline.json').read_text(encoding='utf-8'))
requested=json.loads((ROOT/'requested-overlay-plan.json').read_text(encoding='utf-8'))['prepared'];prepared={};conflicts=[];preserved_deltas=[]
for rel,item in requested.items():
    assert rel in baseline,rel
    live=MAIN/rel;current=baseline[rel];assert live.exists()==current['exists']
    if live.exists():assert hashlib.sha256(live.read_bytes()).hexdigest()==current['sha256'],rel
    new=ROOT/'requested-overlay'/rel;assert hashlib.sha256(new.read_bytes()).hexdigest()==item['sha256']
    previous=json.loads((old/'file-baseline.json').read_text(encoding='utf-8'))[rel]
    if not current['exists']:
        assert not previous['exists'],rel;data=new.read_bytes()
    else:
        assert previous['exists'],rel;base=old/'original'/rel;assert hashlib.sha256(base.read_bytes()).hexdigest()==previous['sha256']
        temp=ROOT/'merge'/rel;temp.parent.mkdir(parents=True,exist_ok=True)
        for suffix,p in [('current',live),('base',base),('requested',new)]:Path(str(temp)+'.'+suffix).write_bytes(p.read_bytes().replace(b'\r\n',b'\n'))
        r=subprocess.run(['git','merge-file','-p',str(temp)+'.current',str(temp)+'.base',str(temp)+'.requested'],capture_output=True)
        if r.returncode:conflicts.append(rel);continue
        data=r.stdout
        if b'\r\n' in live.read_bytes():data=data.replace(b'\n',b'\r\n')
    dest=ROOT/'overlay'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
    prepared[rel]={'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'size':len(data)}
    if data.replace(b'\r\n',b'\n')!=new.read_bytes().replace(b'\r\n',b'\n'):preserved_deltas.append(rel)
plan={'prepared':prepared,'conflicts':conflicts,'requested_source':'17:04 carryover snapshot eeda3e7b','current_changes_preserved':preserved_deltas}
(ROOT/'source-overlay-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');assert not conflicts,conflicts
items=[];keypath=r'Software\Unity\UnityEditor\hyperion\TavernLegend'
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,keypath) as key:
    i=0
    while True:
        try:n,v,t=winreg.EnumValue(key,i)
        except OSError:break
        items.append({'name':n,'value':list(v) if isinstance(v,bytes) else v,'type':t});i+=1
assert not (ROOT/'prefs-registry-private.json').exists()
(ROOT/'prefs-registry-private.json').write_text(json.dumps({'key':keypath,'items':items},ensure_ascii=False,indent=2),encoding='utf-8')
print('Prepared',len(prepared),'requested source files; conflicts',conflicts,'preserved current deltas',preserved_deltas,'prefs',len(items))
