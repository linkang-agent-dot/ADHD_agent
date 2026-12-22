"""Read only fixed X3 refs plus the existing official value-table snapshot."""
from pathlib import Path
import csv,io,json,subprocess
P=Path(__file__).parent
R=r'C:\x3-project'
CACHE=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\接手_20261105\数值配置_v1_1502\整活动价值复核\官方完整道具价值摘录.json')
def git(*args):return subprocess.check_output(['git','-C',R,*args]).decode('utf-8-sig')
def table(name,ref):
 rows=list(csv.reader(io.StringIO(git('show',f'{ref}:gdconfig/tsv/{name}.tsv')),delimiter='\t'))
 h=next(r for r in rows if r and r[0].lower()=='id')
 return [{k:v for k,v in zip(h,r) if k and not k.startswith('列') and v} for r in rows if r and r[0].isdigit()]
out={}
for ref in ['4c1d969709cb2ee037d57feeeb3fc64450700851','origin/dev_festival','origin/dev']:
 d={'sha':git('rev-parse',ref).strip()}
 ao=table('ActvOnline__ActvOnline',ref);d['ao']=[r for r in ao if r['ID'] in {'103015','103016','103017','103791'}]
 ap=table('ActvPack__ActvPack',ref);d['actvpack']=[r for r in ap if r['ID'] in {'3011','3012','3013'}]
 ids={str(n) for n in range(800060,800065)}|{'3791101','13017','13018','13019','13020'}
 for r in d['actvpack']:
  for k,v in r.items():
   if 'pack' in k.lower():ids.update(v.split('|'))
 packs=table('Pack__Pack',ref);d['packs']=[r for r in packs if r['ID'] in ids]
 prices=table('Pack__PackPrice',ref);pids={r['Price'] for r in d['packs']};d['prices']=[r for r in prices if r.get('Id',r.get('ID')) in pids]
 rwids={r['Content'] for r in d['packs']}|{'40630'}
 for r in d['actvpack']:
  for k,v in r.items():
   if 'reward' in k.lower():rwids.update(v.split('|'))
 rewards=table('Reward__Reward',ref);d['rewards']=[r for r in rewards if r.get('RewardID') in rwids]
 itemids={r['ItemID'] for r in d['rewards']}|{'1057','52003','19003','3791001'}
 d['items']=[r for r in table('Item__Item',ref) if r['ID'] in itemids]
 out[ref]=d
values=json.loads(CACHE.read_text(encoding='utf-8'))
out['cached_value_source']=str(CACHE)
out['cached_values']={k:values.get(k) for k in {r['ItemID'] for d in list(out.values()) if isinstance(d,dict) and 'rewards' in d for r in d['rewards']}}
(P/'source_facts.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
d=out['4c1d969709cb2ee037d57feeeb3fc64450700851']
print('ACTVPACK',json.dumps(d['actvpack'],ensure_ascii=False))
print('PACKS',json.dumps([{k:r.get(k) for k in ['ID','Price','Content','Limit','CountLimit','Name']} for r in d['packs']],ensure_ascii=False))
print('W3 rewards',json.dumps([r for r in d['rewards'] if r.get('RewardID') in {'40630'}|{r['Content'] for r in d['packs'] if r['ID'] in {str(n) for n in range(800060,800065)}}],ensure_ascii=False))
print('CACHEDVALUES',json.dumps(out['cached_values'],ensure_ascii=False))
