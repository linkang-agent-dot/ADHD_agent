import csv,io,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'evidence'/'christmas_rescan'
scan=json.loads((ROOT/'catalog_scan.json').read_text(encoding='utf-8')); sha=scan['master_sha']
names=['Reward__Reward','Pack__Pack','Pack__ChainPack','ActvOnline__ActvOnline','TimeCycle__TimeCycle']
t={}
for n in names:
    raw=subprocess.check_output(['git','-C',r'C:\x3-project','show',sha+':gdconfig/tsv/'+n+'.tsv'])
    rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
    t[n]=[dict(zip(rows[5],r)) for r in rows[6:] if r and r[0].isdigit()]
group={r['RewardID'] for r in t['Reward__Reward'] if r['ItemID']=='5303901'}
packs=[r for r in t['Pack__Pack'] if r['Content'] in group]
pids={r['ID'] for r in packs}
chains=[r for r in t['Pack__ChainPack'] if pids & set(r['PackList'].split('|')) or '卡蜜拉' in r['Name']]
aos=[r for r in t['ActvOnline__ActvOnline'] if r['ContentID'] in {c['ID'] for c in chains} or '元旦' in r.get('列1','')]
cycles=[r for r in t['TimeCycle__TimeCycle'] if r['ID'] in {'1513','1824','812','1329','5918','6042'}]
result={'sha':sha,'rewards':sorted(group),'packs':packs,'chains':chains,'related_aos':aos,'timecycles':cycles}
(ROOT/'newyear_mapping.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'timecycles':[{k:v for k,v in r.items() if v} for r in cycles]},ensure_ascii=False,indent=2))
