"""Read-only source snapshot and cash-anchor derivation, no config writes."""
from pathlib import Path
import subprocess,csv,io,json
P=Path(__file__).parent
REPO=r'C:\x3-project'
REF='4c1d969709cb2ee037d57feeeb3fc64450700851'
DF='7c4186d89370596fa5693d71cb3559e8befe1563'
def git(*args):
 r=subprocess.run(['git','-C',REPO,*args],capture_output=True,encoding='utf-8',errors='replace',timeout=120)
 if r.returncode:raise RuntimeError(r.stderr)
 return r.stdout
def table(name,ref=REF):
 rows=list(csv.reader(io.StringIO(git('show',ref+':gdconfig/tsv/'+name+'.tsv')),delimiter='\t'))
 h=next(r for r in rows if r and r[0].casefold()=='id')
 return [{k:v for k,v in zip(h,r) if k and not k.startswith('列') and v} for r in rows if r and r[0].isdigit()]
def selected(name,ids,ref=REF):return [r for r in table(name,ref) if r.get('ID',r.get('Id')) in ids]
facts={'ref':REF,'df':DF}
queries=[('ActvOnline__ActvOnline',{'105609','103791','101412','101047'}),
 ('ActvVisitPack__ActvVisitPack',{'5610'}),('ActvVisitPack__ActvVisitPackReward',{'157','158','159','160'}),
 ('Item__Item',{'1242','3791001'})]
for name,ids in queries:
 facts[name]=selected(name,ids)
 facts[name+'_df']=selected(name,ids,DF)
rewards=table('Reward__Reward')
facts['visit_rewards']=[r for r in rewards if r.get('RewardID') in {'2097','2098'}]
packs=table('Pack__Pack'); prices=table('Pack__PackPrice')
price={r.get('Id',r.get('ID')):r for r in prices}
packids={'130109','130110','130111','130112','130113','212140','212142','212144','212146','212148',
         '3791101','3791102','3791103','3791104','3791105','3791121','3791122','3791123','3791124','3791125'}
anchors=[]
for pack in packs:
 if pack['ID'] not in packids:continue
 rw=[r for r in rewards if r.get('RewardID')==pack.get('Content')]
 anchors.append({'pack':pack,'price_row':price.get(pack.get('Price')),'rewards':rw})
facts['anchors']=anchors
facts['visit_packs_using_stage10']=[r for r in table('ActvVisitPack__ActvVisitPack') if r.get('StageReward')=='10']
chains=table('Pack__ChainPack')
facts['relevant_chains']=[r for r in chains if any(pid in '|'.join(r.values()).split('|') for pid in ['212140','3791101','3791121'])]
(P/'source_facts.json').write_text(json.dumps(facts,ensure_ascii=False,indent=2),encoding='utf-8')
for name,ids in queries:print(name,json.dumps(facts[name],ensure_ascii=False))
print('VISIT_REWARDS',json.dumps(facts['visit_rewards'],ensure_ascii=False))
print('CHAINS',json.dumps(facts['relevant_chains'],ensure_ascii=False))
print('PRICE_SAMPLE',json.dumps(anchors[0]['price_row'],ensure_ascii=False))
print('STAGE10_SHARED',json.dumps([r['ID'] for r in facts['visit_packs_using_stage10']]))
