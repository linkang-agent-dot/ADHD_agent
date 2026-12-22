import csv,io,json,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
D=json.loads((P/'5466_threeway_full_rows.json').read_text(encoding='utf-8'))
R=D['refs']; cache={}
def get(ref,name):
 k=(ref,name)
 if k not in cache:
  p=subprocess.run(['git','-C',r'C:\x3-project','show',R[ref]+':gdconfig/tsv/'+name+'.tsv'],capture_output=True,check=True)
  cache[k]=list(csv.reader(io.StringIO(p.stdout.decode('utf-8-sig')),delimiter='\t'))
 return cache[k]
def entries(ref,name):
 t=get(ref,name);return [dict(zip(t[5],r)) for r in t[6:] if r]
def keyrows(ref,k):return [r for r in get(ref,'i18n/Text__Text')[4:] if r and k in r[0].split('|')]
checks=[]
def check(name,v):
 checks.append({'assertion':name,'pass':bool(v)})
 if not v:raise AssertionError(name)
T='gdconfig/tsv/ActvKVKTask__ActvKvkTask.tsv'; A='gdconfig/tsv/ActvOnline__ActvOnline.tsv'; X='gdconfig/tsv/i18n/Text__Text.tsv'
for dst in ('dev','master'):
 for k in ('119','121','122','123'):
  a=D['cases'][T][k][dst][0]['raw'];b=D['cases'][T][k]['head'][0]['raw']
  check(dst+' task '+k+' all cells except format identical',a[:9]+a[10:]==b[:9]+b[10:])
 for k in ('103911','103912'):
  a=D['cases'][A][k][dst][0]['values'];b=D['cases'][A][k]['head'][0]['values']
  check(dst+' AO '+k+' all fields except ActvDesc identical',all(v==b[f] for f,v in a.items() if f!='ActvDesc'))
fishing=[k for k in D['cases'][X] if k!='TXT_ActvOnline_ActvDesc_103912']
for k in fishing:
 a,b,c=[D['cases'][X][k][r][0]['raw'] for r in ('base','head','5327')]
 check(k+' only empty terminal padding in 5466',a==b[:-1] and b[-1]=='')
 check(k+' 5327 equals 5466 base',a==c)
formats={}
for k in ('119','121','122','123'):
 key='TXT_ActvKvkTask_TaskNameFormat_'+k
 rr=keyrows('head',key);check(key+' exactly one effective row',len(rr)==1)
 check(key+' sixteen nonempty translations with one {0}',len(rr[0][3:19])==16 and all(s and s.count('{0}')==1 for s in rr[0][3:19]))
 formats[key]={'packed_key':rr[0][0],'full_row':rr[0]}
links={}
for ref in ('head','dev','master'):
 tasks=entries(ref,'ActvKVKTask__ActvKvkTask');rewards=entries(ref,'Reward__Reward');items=entries(ref,'Item__Item')
 links[ref]={}
 for k in ('119','121','122','123'):
  task=next(t for t in tasks if t['ID']==k);rw=[r for r in rewards if r['RewardID']==task['Reward']]
  check(ref+' '+k+' reward exists',bool(rw)); detail=[]
  for row in rw:
   item=next((i for i in items if i['ID']==row['ItemID']),None)
   check(ref+' task '+k+' item '+row['ItemID']+' exists',item is not None)
   detail.append({'reward':row,'item':item})
  links[ref][k]={'task':task,'rewards_and_items':detail}
 # Reward group 67130 is the authoritative reason to delete the inaccurate exchange-coin prose.
 check(ref+' 67130 gives item1243 quantity1500',any(r['RewardID']=='67130' and r['ItemID']=='1243' and r.get('MinNum','')=='1500' for r in rewards))
 # Whitelist is operationally shared: no replacement by an old empty list.
 packs={p['ID'] for p in entries(ref,'Pack__Pack')}
 for ao in ('103911','103912'):
  row=next(r for r in entries(ref,'ActvOnline__ActvOnline') if r['ID']==ao)
  wl=row['RechargePointPackWhitelist'].split('|');check(ref+' '+ao+' whitelist unique',len(wl)==len(set(wl)))
  missing=[x for x in wl if x not in packs]
  links[ref]['AO'+ao]={'ContentID':row['ContentID'],'whitelist_count':len(wl),'missing_pack_ids':missing}
  check(ref+' '+ao+' whitelist pack references exist',not missing)
# Check rows with formats are packed together, so splitting must preserve every sibling key.
schema=get('head','ActvKVKTask__ActvKvkTask')[:6]
out={'scope':'read-only; no project/config/git-object mutation','refs':R,'checks':checks,'schema':{'TaskNameFormat_column_zero_based':9,'metadata_cells':[r[9] for r in schema],'row_width':11,'note':'Uses pre-existing unnamed column 9; comment column 10 remains. No append/shift. Text has 4 metadata rows; active languages are columns3:19; 27→28 change is only trailing empty padding.'},'format_text_rows':formats,'reference_chains':links,'five_padding_keys':fishing}
(P/'5466_resolution_evidence.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS',len(checks),'assertions')
print(json.dumps({r:{k:[(v['reward']['RewardID'],v['reward']['ItemID'],v['reward'].get('MinNum')) for v in x['rewards_and_items']] for k,x in ls.items() if 'rewards_and_items' in x} for r,ls in links.items()},ensure_ascii=False))
print(json.dumps(formats,ensure_ascii=False))
