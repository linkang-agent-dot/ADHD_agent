"""Read release-branch history. Keep only selected two-level reward chains."""
from inspect_config import git,table
from query_candidates import OUT
import json,hashlib,collections
IDS=['11600','11601','11602','4903006','4903007','10102','10103','10104','10199','2810005','2810006','2810042','2810045','2009001','2009101','10029','10034','19220','19221']
SPECS=[('pre_cohort','2026-08-04 00:00:00 +0800'),('pre_sales','2026-10-03 00:00:00 +0800'),('sales_end','2026-11-02 00:00:00 +0800')]
out=[]
for label,date in SPECS:
 ref=git('rev-list','-1','--before='+date,'origin/master').strip()
 prefix='gdconfig/'
 if not git('ls-tree','--name-only',ref,'gdconfig/tsv/Pack__Pack.tsv').strip():
  # The legitimate master subtree import contains complete prior config history.
  # Stay in x3-project; never query the retired physical config repository.
  ref=git('rev-list','-1','--before='+date,'c5575f1c144^2').strip()
  prefix=''
 ts={n:table(n,ref,prefix) for n in ['Pack__Pack','Pack__PackPrice','Reward__Reward','Item__Item','TimeCycle__TimeCycle','ItemObtain__ItemObtain']}
 p={r[0]:r for r in ts['Pack__Pack'][6:] if r and r[0] in IDS};it={r[0]:r for r in ts['Item__Item'][6:] if r};pr={r[0]:r for r in ts['Pack__PackPrice'][6:] if r}
 rw=collections.defaultdict(list)
 for r in ts['Reward__Reward'][6:]:
  if len(r)>8:rw[r[1]].append(r)
 entry={'label':label,'cutoff':date,'commit':ref,'path_prefix':prefix,'commit_time':git('show','-s','--format=%ci',ref).strip(),'packs':{}}
 for i,r in p.items():
  rewards=rw[r[13]]
  entry['packs'][i]={'pack':r,'usd':int(pr[r[7]][1])/100 if r[7] in pr else None,
   'rewards':rewards,'items':{z[3]:it.get(z[3]) for z in rewards},
   'timecycle':[v for v in ts['TimeCycle__TimeCycle'][6:] if v and v[0]==r[19]],
   'itemobtain':[v for v in ts['ItemObtain__ItemObtain'][6:] if i in '|'.join(v).split('|')],
   'content_signature':hashlib.sha256(json.dumps([r[7],r[9],r[13],[[z[1],z[2],z[3],z[5],z[6],z[7],z[8]] for z in rewards]],sort_keys=True).encode()).hexdigest()}
 out.append(entry)
(OUT/'config_evidence.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
for i in IDS:
 e=[v['packs'].get(i,{}) for v in out];print(i,'price',e[-1].get('usd'),'exists',[bool(v) for v in e],'content_stable',len({v.get('content_signature') for v in e})==1)
