"""Freeze tracked source files at pinned Git commits; never checkout or modify either repository."""
import hashlib,json,subprocess
from pathlib import Path
from probe_sources import ROOT

def git(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args])

p2=Path(r'E:\P2\client'); x3=Path(r'C:\x3-project')
pins={'p2':git(p2,'rev-parse','HEAD').decode().strip(), 'x3_df':git(x3,'rev-parse','origin/dev_festival').decode().strip(),'x3_dev':git(x3,'rev-parse','origin/dev').decode().strip()}
manifest={'pins':pins,'files':[]}
p2paths=git(p2,'ls-tree','-r','--name-only',pins['p2'],
 'gs/game/play/internal/domain/actvdom/monstermonopolydom',
 'gs/game/play/internal/domain/actvdom/utilpackdom',
 'gs/game/play/internal/domain/iapdom/hiap',
 'client/Assets/P2/GameScript/Activity/MonsterMonopoly',
 'client/Assets/P2/GameScript/Activity/UIActivitySmallRandomPackageRecordModule',
 'client/Assets/P2/GameScript/GameLogic/Activity/Module/MonsterMonopoly').decode('utf-8').splitlines()
p2paths=[p for p in p2paths if p.endswith(('.cs','.go')) and 'generated' not in p and not p.endswith('_test.go')]
p2paths += ['gs/gdconf/def_monster_monopoly.go','client/Assets/P2/GameScript/Activity/Gen/Auto_UIActivityMonsterMonopoly.cs','client/Assets/P2/GameScript/Activity/Gen/Auto_UIActivitySmallRandomPackageRecordModule.cs','client/Assets/P2/GameScript/GameLogic/Activity/Module/ActivitySmallRandomPackageRecordModule.cs']
x3paths=git(x3,'ls-tree','-r','--name-only',pins['x3_df'], 'server/GameServer.Hotfix/PlayerMeta/Activity','server/GameServer.Hotfix/ServerActivityMeta','client/Assets/Scripts/UI/Actv','gdconfig/tsv').decode('utf-8').splitlines()
x3paths=[p for p in x3paths if p.endswith(('.cs','.tsv')) and (any(k in Path(p).name for k in ['Voyage','LuckyWheel','PayGacha']) or Path(p).name in ['Pack__Pack.tsv','Pack__PackPrice.tsv','Pack__ChainPack.tsv','Reward__Reward.tsv','ActvOnline__ActvOnline.tsv'])]
for group,repo,paths,pin in [('p2',p2,p2paths,pins['p2']),('x3',x3,x3paths,pins['x3_df'])]:
    for p in paths:
        raw=git(repo,'show',pin+':'+p)
        out=ROOT/'evidence'/group/p
        out.parent.mkdir(parents=True,exist_ok=True); out.write_bytes(raw)
        manifest['files'].append({'project':group,'path':p,'commit':pin,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
(ROOT/'evidence/source_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'pins':pins,'files':len(manifest['files'])},indent=2))
