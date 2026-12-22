import csv,hashlib,json,subprocess,collections
from pathlib import Path
from probe_sources import ROOT,CFG,table

EV=ROOT/'evidence'
manifest=json.loads((EV/'source_manifest.json').read_text(encoding='utf-8'))
P2=Path(r'E:\P2\client'); X3=Path(r'C:\x3-project')

def freeze(group,repo,p):
    pin=manifest['pins']['p2' if group=='p2' else 'x3_df']
    raw=subprocess.check_output(['git','-C',str(repo),'show',pin+':'+p])
    out=EV/group/p; out.parent.mkdir(parents=True,exist_ok=True); out.write_bytes(raw)
    manifest['files']=[x for x in manifest['files'] if not (x['project']==group and x['path']==p)]
    manifest['files'].append({'project':group,'path':p,'commit':pin,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})

for p in [
 'client/Assets/P2/Res/UI/Prefab/Activity/Module/21201437.prefab',
 'client/Assets/P2/Res/UI/Prefab/Activity/Module/21201567.prefab',
 'client/Assets/P2/Res/UI/Prefab/Activity/Module/21201567.prefab.meta',
 'client/Assets/P2/Res/UI/Prefab/Activity/Module/21201724.prefab',
 'client/Assets/P2/GameScript/GameCommonRender/UI/Activity/Core/ActivityCache.cs',
 'gs/game/play/internal/ctl_monster_monopoly.go',
]:
    exists=subprocess.run(['git','-C',str(P2),'cat-file','-e',manifest['pins']['p2']+':'+p],capture_output=True).returncode==0
    if exists:freeze('p2',P2,p)
for p in [
 'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.cs',
 'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.AchievePack.cs',
 'client/Assets/Scripts/CSShared/Common/Endow/EndowHelper.cs',
 'client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs',
]:freeze('x3',X3,p)
for item in manifest['files']:
    if item['path'].endswith('/21201570.prefab'):
        item['scope_status']='excluded_wrong_input_retained_for_audit'
        item['reason']='21201570 is MarchEffectGachaBp, not the old alien main module 21201567.'
(EV/'source_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')

def readp(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        rr=csv.DictReader(f,delimiter='\t'); _=rr.fieldnames; out=[]
        while True:
            line=rr.line_num+1
            try:r=next(rr)
            except StopIteration:break
            out.append({'_line':line,**r})
    return out

legacy=Path(r'E:\P2\_bak_Config_submodule_20260709\fo\config')
act=next(r for r in readp(legacy/'activity_config.tsv') if r['A_INT_id']=='21127704')
ids={str(c['id']) for c in json.loads(act['A_ARR_activity_components'])}
old={'activity_config':[act]}
for name in ['activity_monopoly_gacha_map','activity_monopoly_gacha_reward','activity_monopoly_monster','activity_ui_template','activity_special','activity_package']:
    rows=readp(legacy/(name+'.tsv'))
    if name=='activity_ui_template': keep={act['A_INT_ui_template']}
    else: keep=ids
    old[name]=[r for r in rows if r['A_INT_id'] in keep]
    if name=='activity_monopoly_gacha_reward':
        old[name]=[r for r in rows if r['A_INT_map_id']=='21510014']
old['_provenance']={'path':str(legacy),'snapshot':'archived pre-update configuration (known 2026-07-09), not a live-server read','sha256':{n:hashlib.sha256((legacy/(n+'.tsv')).read_bytes()).hexdigest() for n in old}}
(EV/'p2_legacy_rows.json').write_text(json.dumps(old,ensure_ascii=False,indent=2),encoding='utf-8')
print('LEGACY',act['A_INT_ui_template'],json.loads(act['A_MAP_text']),{k:len(v) for k,v in old.items() if not k.startswith('_')})
print('LEGACY MAP',old['activity_monopoly_gacha_map'])
print('LEGACY BOSS',collections.Counter((r['A_INT_monster_level'],r['A_INT_health'],r['A_INT_weight']) for r in old['activity_monopoly_monster']))

def xrows(name):
    p=EV/'x3/gdconfig/tsv'/(name+'.tsv')
    with p.open(encoding='utf-8-sig',newline='') as f:
        rr=csv.reader(f,delimiter='\t'); headers=None; out=[]
        while True:
            line=rr.line_num+1
            try:r=next(rr)
            except StopIteration:break
            if not r:continue
            if r[0] in ['ID','Id']:headers=r;continue
            if headers is not None and r[0].isdigit():out.append({'_line':line,**dict(zip(headers,r))})
    return out
x={n:xrows(n) for n in ['ActvOnline__ActvOnline','ActvVoyage__ActvVoyage','ActvVoyage__ActvVoyageIsland','ActvVoyage__ActvVoyageEvent','ActvLuckyWheel__ActvLuckyWheel','ActvPayGacha__ActvPayGacha','Pack__PackPrice']}
print('AO HEAD',list(x['ActvOnline__ActvOnline'][0]))
print('AO VOYAGE', [{k:r.get(k) for k in ['_line','ID','ActvName','ActvType','ContentID']} for r in x['ActvOnline__ActvOnline'] if r.get('ActvType')=='28'][-8:])
print('VOYAGE',x['ActvVoyage__ActvVoyage'][-5:])
print('PRICES',[(r.get('Id'),r.get('Dollar')) for r in x['Pack__PackPrice']])
x['ActvOnline__ActvOnline']=[r for r in x['ActvOnline__ActvOnline'] if r.get('ActvType') in ['28','10','69']]
(EV/'x3_rows.json').write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
