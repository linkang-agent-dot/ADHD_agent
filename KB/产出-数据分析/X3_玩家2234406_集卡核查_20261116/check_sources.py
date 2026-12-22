import sys,json,csv,io,subprocess,collections
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
P=Path(__file__).resolve().parent
def load(name):
    text=subprocess.check_output(['git','-C',r'C:\x3-project','show','origin/master:gdconfig/tsv/'+name+'.tsv'],encoding='utf-8')
    rs=list(csv.reader(io.StringIO(text),delimiter='\t')); i=next(i for i,r in enumerate(rs) if r and r[0].lower()=='id')
    return [dict(zip(rs[i],r)) for r in rs[i+1:] if r and r[0].isdigit()]
out={}
for table,ids in [('Shop__ShopItemCfg',[str(n) for n in range(1602001,1602005)]+[str(n) for n in range(1603001,1603008)]),('Pack__Pack',[str(n) for n in range(2081001,2081007)]),('Pack__PackPrice',[])]:
    rs=load(table)
    if ids:rs=[r for r in rs if next(iter(r.values())) in ids]
    else:rs=[r for r in rs if any(v in ['19.99','29.99','49.99','2.99'] for v in r.values())]
    out[table]=rs
    for r in rs:print(table,{k:v for k,v in r.items() if v})
cfg=json.loads((P/'config.json').read_text(encoding='utf-8'))['tables']
rewards=cfg['Reward__Reward']
for r in rewards:
    if r['RewardID'] in ['826147','826148','826149']:
        print('SUBREWARD',{k:v for k,v in r.items() if v})
out['reward_roots']=[r for r in rewards if r['RewardID'] in ['826147','826148','826149']]
gt=json.loads((P/'blackfriday_ground_truth.json').read_text(encoding='utf-8'))
source=collections.Counter()
for r in gt['rows']:
    if r['ct']=='1' and r['asset'] in ['Item_230012','Item_230013','Item_230016','Item_230017'] and r['time']<=gt['completion_time']:
        source[(r['asset'],r['reason'],r['sub'])]+=r['qty']
print('SOURCE_TOTAL',list(source.items()))
out['sources']=[dict(item=k[0],reason=k[1],sub=k[2],qty=v) for k,v in source.items()]
(P/'source_config.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
