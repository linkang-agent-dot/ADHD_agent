"""Read-only source preservation, new-reference and borrowed DK audit."""
import csv, io, json, re, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8');csv.field_size_limit(10**9)
WT=Path(r'D:/X3Worktrees/xmas-pkg1-reuse-20261124-b');OUT=Path(__file__).resolve().parent.parent
m=json.loads((OUT/'clone_manifest.json').read_text(encoding='utf-8'));base=m['base']
def git(*args):return subprocess.check_output(['git','-C',str(WT),*args])
# Export can leave ignored files whose names mimic table names. Only tracked TSVs are sources.
files={Path(p).stem.split('__')[-1]:WT/p for p in git('ls-files','gdconfig/tsv').decode().splitlines() if p.endswith('.tsv') and '/i18n/' not in p}
cache={}
def tab(name):
 if name not in cache:
  p=files[name];it=csv.reader(io.StringIO(p.read_text(encoding='utf-8-sig')),delimiter='\t');h=[next(it) for _ in range(6)];rs=[r for r in it if r and r[0].isdigit()];cache[name]=(h,rs)
 return cache[name]
refs=[];art=[];source=[];newrows={}
for name in m['tables']:
 h,rs=tab(name);p=files[name];old=git('show',base+':'+p.relative_to(WT).as_posix());cur=p.read_bytes()
 assert cur.startswith(old),('old bytes modified',name)
 suffix=cur[len(old):].decode('utf-8');added=[line.rstrip('\r').split('\t') for line in suffix.split('\n') if line.split('\t',1)[0].isdigit()]
 assert len(added)==m['tables'][name],('new row count',name)
 newrows[name]=added;source.append({'table':name,'old_bytes_preserved':True,'new_rows':len(added)})
 have=[r[0] for r in rs]
 for r in added:assert have.count(r[0])==1,('duplicate new PK',name,r[0])
 for r in added:
  for j,v in enumerate(r):
   if j>=len(h[5]) or not v:continue
   for dk in re.findall(r'DK_[A-Za-z0-9_&]+',v):art.append({'table':name,'id':r[0],'field':h[5][j],'dk':dk})
   ref=h[2][j] if j<len(h[2]) else ''
   if not ref:continue
   target,*col=ref.split('.')
   if target not in files:continue
   th,tr=tab(target);key=col[0] if col else ('RewardID' if target=='Reward' else th[5][0])
   if key not in th[5]:continue
   k=th[5].index(key);valid={row[k] for row in tr if len(row)>k}
   for token in re.findall(r'\d+',v):
    if token!='0' and token not in valid:refs.append({'table':name,'id':r[0],'field':h[5][j],'value':token,'target':ref})

# Registered, non-null GUIDs from the same frozen branch. No shared Unity reads/writes.
dkfiles=git('ls-tree','-r','--name-only',base,'--','client/Assets/Editor/Config/DisplayKey/').decode().splitlines()
dkfiles=[p for p in dkfiles if p.endswith('.asset') and '/iOS/' not in p]
registry={}
for p in dkfiles:
 text=git('show',base+':'+p).decode('utf-8-sig',errors='replace')
 for match in re.finditer(r'^  - key: (.+?)\r?\n(.*?)(?=^  - key: |\Z)',text,re.M|re.S):
  guid=re.search(r'^    guid: (\w+)',match[2],re.M)
  if guid and set(guid[1])!={'0'}:registry['DK_'+match[1].strip()]=p
shared_art=OUT/'待换圣诞图_共享岛屿事件.csv'
if shared_art.exists():art.extend(csv.DictReader(shared_art.open(encoding='utf-8-sig')))
missing=[]
for a in art:
 a['registry']=registry.get(a['dk'],'')
 themed=any(k in a['dk'].lower() for k in ['bf_','blackfriday','thanksgiving','anniv_checkin','card_image_97','card_97_face1','video_elina','multi_tier_buy'])
 a['deadline']='2026-12-01' if themed else ''
 a['status']=a.get('status') or ('待换圣诞图' if themed else '沿用公共资源')
 if not a['registry']:missing.append(a)
with (OUT/'待换圣诞图.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['table','id','field','dk','registry','deadline','status']);w.writeheader();w.writerows(art)

# Configuration evidence for the exact requested guarantees and identity rewards.
def by(name,field,value):
 h,rows=tab(name);j=h[5].index(field);return [{k:v for k,v in zip(h[5],r) if v} for r in rows if len(r)>j and r[j]==str(value)]
nodes={(a,b,c):d for a,b,c,d in m['nodes']}
craft=by('ActvCrafting','ID',nodes['ActvCrafting','ID','1521'])[0]
guarantee=by('ActvCraftingOtherReward','Group',craft['OtherRewardGroup']);guarantee=next(x for x in guarantee if x['NeedTime']=='4000')
guarantee_reward=by('Reward','RewardID',guarantee['RewardID']);assert any(x.get('ItemID')=='5304702' for x in guarantee_reward)
private=by('ActvTask','ContentID',nodes['ActvTask','ContentID','653']);assert any(x.get('Count')=='8000' for x in private)
private_reward=by('Reward','RewardID',private[0]['Reward']);assert any(x.get('ItemID')=='5304704' for x in private_reward)
slots=[r for r in newrows['RankRewardSlotCfg']];rh=tab('RankRewardSlotCfg')[0][5]
rank_items={x['ItemID'] for r in slots for x in by('Reward','RewardID',r[rh.index('RewardID')])}
assert '5304711' in rank_items
ex=by('ActvExchange','ContentID',nodes['ActvExchange','ContentID','1357']);assert any(x.get('ChangeItem')=='5304712' for x in ex)
stages=by('ActvScoreMulti','ContentID',nodes['ActvScoreMulti','ContentID','727']);assert len(stages)==7 and all(int(x['StageDuration'])==1 for x in stages)
oap=newrows['OapTopUp'];oh=tab('OapTopUp')[0][5];assert len(oap)==12 and all(r[oh.index('Guard')]=='2' for r in oap)
numeric={}
for name,fields in [('Reward',['ItemType','MinNum','MaxNum','DropType','DropPara','GoodsQuality','ExtParams1','ExtParams2']),('Pack',['Price','GemPrice','PackType','BuyCount'])]:
 h,rows=tab(name);old=git('show',base+':'+files[name].relative_to(WT).as_posix()).decode('utf-8-sig')
 it=csv.reader(io.StringIO(old),delimiter='\t');[next(it) for _ in range(6)]
 oldrows={r[0]:r for r in it if r and r[0].isdigit()};now={r[0]:r for r in rows}
 ps=[r for r in m['provenance'] if r['table']==name];diff=[]
 for p in ps:
  for field in fields:
   j=h[5].index(field)
   if oldrows[p['source']][j]!=now[p['new']][j]:diff.append([p['new'],field])
 assert not diff,('numeric changes',name,diff)
 numeric[name]={'rows':len(ps),'fields_compared':fields,'differences':diff}
(OUT/'numeric_preservation.json').write_text(json.dumps({'base':base,'tables':numeric},ensure_ascii=False,indent=2),encoding='utf-8')
bh=tab('BattlePassScoreReward')[0][5]
assert all(int(r[0])==int(r[bh.index('Group')])*100+int(r[bh.index('Level')]) for r in newrows['BattlePassScoreReward'])
kh=tab('ActvKvkTask')[0][5]
assert all(r[kh.index('Parameter1')]==r[kh.index('Group')] for r in newrows['ActvKvkTask'] if r[kh.index('TaskType')]=='902')
ph=tab('Pack')[0][5];anchors=[r for r in newrows['Pack'] if r[ph.index('PackType')]=='30']
assert len(anchors)==5 and all(r[ph.index('ContentID')]==m['ao']['101047'] for r in anchors)
owner=by('ActvOnline','ID',m['ao']['101047'])[0]
assert set(owner['ActivityBoundPacks'].split('|'))=={r[0] for r in anchors}
result={'base':base,'tables':source,'new_ref_errors':refs,'borrowed_dk_rows':len(art),'unique_dks':len({x['dk'] for x in art}),'missing_dks':missing,
 'guarantee_4000':guarantee_reward,'private_800_usd':private_reward,'rank_has_5304711':True,'exchange_has_5304712':True,'tavern_days':7,
 'oap_keys':[r[oh.index('Key')] for r in oap],'bp_ids_derived':True,'daily_902_group_correct':True,'anchor_owner_correct':True,'numeric_preservation':numeric}
(OUT/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ['tables','guarantee_4000','private_800_usd','missing_dks']},ensure_ascii=False,indent=2))
print('missing DK:',len(missing),[x['dk'] for x in missing][:20]);print('preserved original tables:',len(source))
