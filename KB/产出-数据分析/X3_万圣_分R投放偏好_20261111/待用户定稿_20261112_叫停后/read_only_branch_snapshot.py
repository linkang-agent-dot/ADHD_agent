"""只读已fetch的三个分支和MR固定tip，按英文字段抽取，保留16语言原文。"""
from pathlib import Path
import subprocess,csv,io,json,re,hashlib
HERE=Path(__file__).resolve().parent
REPO=r'D:\x3p-wt-daily-recharge-df-20261112'
LANGS=['cn','en','sp','fr','id','de','kr','zh','ru','ua','jp','it','pl','po','tr','th']
AO_IDS=['100652','100653','100654','100655','100656','103911','103912']
KEYS={f'TXT_ActvOnline_{field}_{ident}' for ident in AO_IDS for field in ['ActvName','ActvDesc']}
KEYS|={f'TXT_TaskType_{field}_{ident}' for ident in ['901','902'] for field in ['EventTxt','EventTxt2']}
KEYS|={'TXT_Item_Name_180200','TXT_Item_Desc_180200','TXT_Item_Name_1243'}
def git(*args):return subprocess.check_output(['git','-C',REPO,*args])
def table(ref,name):
 raw=git('show',ref+':gdconfig/tsv/'+name)
 rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
 return {r[0]:dict(zip(rows[5],r)) for r in rows[6:] if r and r[0]}
def pick(row,fields):return None if row is None else {k:row.get(k) for k in fields}
def whitelist(raw):return re.findall(r'\d+',raw or '')
def scan(ref):
 sha=git('rev-parse',ref).decode().strip()
 ao=table(sha,'ActvOnline__ActvOnline.tsv')
 kvk=table(sha,'ActvKVKTask__ActvKvkTask.tsv')
 tasks=table(sha,'ActvTask__ActvTask.tsv')
 rewards=table(sha,'Reward__Reward.tsv')
 items=table(sha,'Item__Item.tsv')
 types=table(sha,'TaskType__TaskType.tsv')
 links=table(sha,'ActvOnline__ActvEmbeddedTask.tsv')
 texts={}
 rows=csv.reader(io.StringIO(git('show',sha+':gdconfig/tsv/i18n/Text__Text.tsv').decode('utf-8-sig')),delimiter='\t')
 langcols=next(rows)
 for _ in range(3):next(rows)
 for r in rows:
  if not r:continue
  for key in set(r[0].split('|'))&KEYS:
   texts[key]={lang:(r[langcols.index(lang)] if langcols.index(lang)<len(r) else '') for lang in LANGS}
 daily={}
 for ident in ['103911','103912']:
  row=ao.get(ident)
  daily[ident]=[pick(r,['ID','Group','SortId','TaskType','Count','Parameter1','PreTrace','Reward','TaskNameFormat']) for r in kvk.values() if row and r.get('Group')==row.get('ContentID')]
 hosts={}
 for ident in ['100652','100653']:
  row=ao.get(ident)
  hosts[ident]=[pick(r,['ID','ContentID','TaskType','Count','Parameter1','PreTrace','Reward','CustomTaskText']) for r in tasks.values() if row and r.get('ContentID')==row.get('ContentID')]
 reward_ids={'67130','67131','67132','67121','15720004'}
 reward_ids.update(r['Reward'] for rows in daily.values() for r in rows)
 summary={}
 for group in sorted(reward_ids):
  rr=[pick(r,['ID','RewardID','ItemID','MinNum','MaxNum','DropType','DropPara']) for r in rewards.values() if r.get('RewardID')==group]
  summary[group]={'count':len(rr),'rows':rr,'sha256':hashlib.sha256(json.dumps(rr,sort_keys=True).encode()).hexdigest()}
 aofields=['ID','IsOn','ActvName','ActvDesc','ActvType','ContentID','TimeController','UIOverride','ActvGroup','ItemRecycle']
 result={'ref':ref,'sha':sha,'AO':{},'daily_tasks':daily,'host_tasks':hosts,'Reward':summary,
  'Item180200':pick(items.get('180200'),['ID','Name','Desc','DK_Icon','DK_Background','UseEffect','UseParameter']),
  'TaskType':{ident:pick(types.get(ident),['ID','EnumName','EventTxt','EventTxt2','ItemObtain','JumpType']) for ident in ['901','902']},
  'embedded':[pick(r,['ID','IsOn','HostActvID','ChildActvID','SortOrder','HideChildEntry']) for r in links.values() if r.get('ChildActvID') in ['103911','103912']], 'Text':texts}
 for ident in AO_IDS:
  row=ao.get(ident);value=pick(row,aofields)
  if row:
   packs=whitelist(row.get('RechargePointPackWhitelist'))
   value['whitelist_count']=len(packs);value['slot8']=[p for p in packs if p in [str(x) for x in range(3791101,3791107)]+['3791201','3791202']]
  result['AO'][ident]=value
 return result
snapshots={name:scan(ref) for name,ref in [('dev','origin/dev'),('dev_festival','origin/dev_festival'),('master','origin/master'),('MR5466','5f36cc3595b8cf38c3d42f2c96b16068a76493d4')]}
(HERE/'三分支与MR完整现查.json').write_text(json.dumps(snapshots,ensure_ascii=False,indent=2),encoding='utf-8')
short={}
for name,s in snapshots.items():
 short[name]={'sha':s['sha'],'daily':{ident:{'AO':s['AO'][ident],'tasks':s['daily_tasks'][ident]} for ident in ['103911','103912']},
  'rewards':{k:{'count':v['count'],'items':[(r['ItemID'],r['MinNum']) for r in v['rows'][:2]]} for k,v in s['Reward'].items()},'item180200':s['Item180200'],
  'text_cn':{k:v['cn'] for k,v in s['Text'].items() if k.startswith('TXT_ActvOnline_') and any(k.endswith(x) for x in ['103911','103912','100652','100653'])}}
(HERE/'三分支摘要.json').write_text(json.dumps(short,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({name:{'sha':value['sha'],'daily_tasks':{k:len(v) for k,v in value['daily_tasks'].items()}} for name,value in snapshots.items()},ensure_ascii=False))
