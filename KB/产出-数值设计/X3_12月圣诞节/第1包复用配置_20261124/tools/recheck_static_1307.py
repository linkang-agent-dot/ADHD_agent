"""Read-only fresh evidence for the 13:07 review follow-up; no runtime claims."""
import csv, io, json, subprocess, hashlib
from pathlib import Path
from datetime import datetime, timezone

ROOT=Path('D:/X3Worktrees/xmas-pkg1-reuse-20261124-b')
OUT=Path(__file__).resolve().parent.parent
M=json.loads((OUT/'clone_manifest.json').read_text(encoding='utf-8'))
def git(*args):
    return subprocess.check_output(['git','-C',str(ROOT),*args])
HEAD=git('rev-parse','HEAD').decode().strip()
assert HEAD=='16da03cb11f9328afea3b0af350b4fa9c2a497b5'
FILES={p.stem.split('__')[-1]:p for p in (ROOT/'gdconfig/tsv').glob('*.tsv')}
cache={}
def tab(name):
    if name not in cache:
        it=csv.reader(io.StringIO(FILES[name].read_text(encoding='utf-8-sig')),delimiter='\t')
        hs=[next(it) for _ in range(6)]
        cache[name]=[dict(zip(hs[5],r)) for r in it if r and r[0].isdigit()]
    return cache[name]
def row(name,rid):
    return next(r for r in tab(name) if r['ID']==str(rid))
def textmap(raw):
    it=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),delimiter='\t')
    h=next(it);next(it);next(it)
    langs=h[3:19];data={}
    for r in it:
        if not r or not r[0] or r[0] in ('键值','optional','string'):continue
        for key in r[0].split('|'):
            data[key]=dict(zip(langs,(r+['']*19)[3:19]))
    return data
textfile=ROOT/'gdconfig/tsv/i18n/Text__Text.tsv'
before=textmap(git('show',M['base']+':gdconfig/tsv/i18n/Text__Text.tsv'))
after=textmap(textfile.read_bytes())
lost=sorted(set(before)-set(after));changed=[k for k in before if k in after and before[k]!=after[k]]
newkeys=sorted(set(after)-set(before))
assert not lost and not changed and len(newkeys)==312, {'old':len(before),'new':len(newkeys),'lost':lost[:3],'changed':changed[:3]}
sources=[]
for table in M['tables']:
    file=FILES[table];old=git('show',M['base']+':'+file.relative_to(ROOT).as_posix())
    assert file.read_bytes().startswith(old),table
    sources.append(table)
ao={r['ID']:r for r in tab('ActvOnline') if r['ID'] in set(M['ao'].values())}
schedules=[r for r in tab('ActvGroupSchedule') if r.get('MainActvID') in ao]
children={r['ActvID'] for r in schedules}
cash=[r for r in tab('Pack') if r['ID'] in {v['new'] for v in M['provenance'] if v['table']=='Pack'} and r.get('IsOn')=='1' and r.get('Price') not in ('','0') and r.get('GemPrice') in ('','0')]
whitelist={rid:{'cash_pack_count':len(cash),'missing':[r['ID'] for r in cash if r['ID'] not in set(ao[rid]['RechargePointPackWhitelist'].split('|'))]} for rid in ['10072147','10072154','10072155','10072158','10072159']}
assert all(not x['missing'] for x in whitelist.values())
recycles=[]
for rid,a in ao.items():
    for pair in a.get('ItemRecycle','').split('|'):
        if not pair:continue
        item,group=pair.split(',')
        rewards=[{k:r.get(k,'') for k in ['ID','RewardID','ItemID','MinNum','MaxNum','DropType','DropPara']} for r in tab('Reward') if r['RewardID']==group]
        assert rewards
        recycles.append({'ao':rid,'item':item,'reward_group':group,'reward':rewards})
art=json.loads((OUT/'borrowed_assets.json').read_text(encoding='utf-8'))
assert art['count']==art['passed']==73
audit=json.loads((OUT/'audit.json').read_text(encoding='utf-8'))
assert not audit['new_ref_errors']
export_log=OUT/'export_after_daily_whitelist.log'
derived={}
for name in ['Item','ActvOnline','ActvScoreMulti','BattlePassScoreReward']:
    file=ROOT/'gdconfig/temp_dev/ProtoGen'/(name+'.bytes')
    assert file.exists() and file.stat().st_size>0,name
    derived[name]={'path':str(file),'size':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}
data={'head':HEAD,'checked_utc':datetime.now(timezone.utc).isoformat(),
      'source_preservation':{'tables':sources,'count':len(sources),'all_old_bytes_preserved':True},
      'i18n_key_preservation':{'old_keys':len(before),'new_keys':len(newkeys),'lost':lost,'changed_old_values':changed,'expected_new_keys':newkeys,'blank_translation_is_not_key_loss':True,'parser':'official csv-aware parsing; live col0 aliases, exclude optional/string/键值 headers; prior 107902 included these 3 header keys'},
      'declared_schema_references':{'errors':audit['new_ref_errors'],'authority':'X3 TSV schemas, not P2 Google Sheet activity_* QA'},
      'whitelist_scoped_cash_skus':whitelist,'cash_pack_ids':[r['ID'] for r in cash],
      'deploy_structure':{'independent_15':sorted(set(ao)-children),'automatic_5':sorted(children),'schedules':schedules,'actual_tickets_checked':False},
      'all_recycle_units':recycles,'borrowed_default_dk':{'count':73,'passed':73,'evidence':'borrowed_assets.json','runtime_loaded':False},
      'official_full_export':{'exit':0,'log':str(export_log),'sha256':hashlib.sha256(export_log.read_bytes()).hexdigest(),'artifacts':derived,'runtime_loaded':False}}
(OUT/'static_recheck_1307.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
print(json.dumps({'head':HEAD,'old_keys':len(before),'new_keys':len(newkeys),'source_tables':len(sources),'cash_skus':len(cash),'dk':73,'independent':len(set(ao)-children),'children':len(children)},ensure_ascii=False))
