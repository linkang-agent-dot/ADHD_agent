"""Pinned branch resource inventory; read-only Git access, evidence written only in KB."""
import csv,io,json,re,hashlib,collections
from snapshot import Snapshot,ROOT,PINS
csv.field_size_limit(10**9)

def tidy(r):return {k:v for k,v in r.items() if not k.startswith('列') and v not in ['',None]}
def nums(v):return set(re.findall(r'(?<![A-Za-z_])\d+',v or ''))
class Audit:
 def __init__(self,label):
  self.s=Snapshot(label);self.rows={};self.selected={};self.dks=collections.defaultdict(list);self.direct=collections.defaultdict(list);self.textkeys=set();self.displays=collections.defaultdict(list);self.paths=collections.defaultdict(list)
  for p in self.s.tree:
   if p.startswith('client/Assets/Editor/Config/DisplayKey/') and p.endswith('.asset'):
    t=self.s.text(p)
    for m in re.finditer(r'^  - key: ([^\n]+)\n(.*?)(?=^  - key:|\Z)',t,re.M|re.S):
     b=m.group(2);g=re.search(r'guid: (\w+)',b);e=re.search(r'exportCode: (\d)',b)
     self.displays['DK_'+m.group(1).strip()].append({'asset':p,'line':t.count('\n',0,m.start())+1,'guid':g.group(1) if g else '', 'export':e.group(1) if e else '0'})
   if p.startswith('client/Assets/Res/Config/DisplayKey/') and p.endswith('.asset'):
    t=self.s.text(p);mv=re.search(r'^    values:',t,re.M);mk=re.search(r'^    keys:',t,re.M)
    if not(mv and mk):continue
    keys=re.findall(r'^    - (?!key:)(.+)',t[mk.end():mv.start()],re.M)
    vals=list(re.finditer(r'^    - key: (.+)\n\s+objPath: ?([^\n]*)',t[mv.end():],re.M))
    for k,m in zip(keys,vals):self.paths[k.strip()].append({'asset':p,'line':t.count('\n',0,mv.end()+m.start())+1,'value_key':m.group(1).strip(),'path':'client/'+m.group(2).strip()})
  self.const=self.s.text('client/Assets/Scripts/Config/DisplayKeyConfig.cs') or ''
  self.whitelist=self.s.text('client/Assets/Editor/Config/tableResInfo.txt') or ''
 def table(self,n):
  if n not in self.rows:self.rows[n]=[tidy(r) for r in self.s.table(n)]
  return self.rows[n]
 def select(self,n,pred):
  rs=[r for r in self.table(n) if pred(r)];bucket=self.selected.setdefault(n,{})
  for r in rs:bucket[r['_id']]=r
  return rs
 def one(self,n,ids):return self.select(n,lambda r:r['_id'] in set(map(str,ids)))
 def adddk(self,k,why):
  if k and k.startswith('DK_') and k not in {'DK_Background','DK_CollectIcon','DK_HeadIcon','DK_Model','DK_Spine','DK_Video','DK_SkinBg','DK_Fullbody','DK_HeroCard','DK_Icon','DK_InteractBackground','DK_InteractDrinkLockedFirstFrame','DK_InteractDrinkVideo','DK_InteractWhisperLockedFirstFrame','DK_InteractWhisperVideo','DK_SkinListFrame','DK_Role','DK_HalfIcon','DK_DrinkLocked','DK_WhisperLocked','DK_ClubBackground','DK_DrinkVideo','DK_WhisperVideo'} and why not in self.dks[k]:self.dks[k].append(why)
 def extract(self,r,why):
  for k,v in r.items():
   for dk in re.findall(r'DK_[\w]+',str(v)):self.adddk(dk,why+':'+k)
   self.textkeys.update(re.findall(r'\b(?:Text|TXT)_[\w]+',str(v)))
 def filecheck(self,p):
  present=p in self.s.tree;meta=self.s.text(p+'.meta') if present else None;g=re.search(r'^guid: (\w+)',meta or '',re.M)
  return {'path':p,'exists':present,'blob':self.s.tree.get(p),'meta_guid':g.group(1) if g else None}
 def checkdk(self,k):
  ds=self.displays.get(k,[]);ps=self.paths.get(k,[]);rr=[]
  for v in ps:
   f=self.filecheck(v['path']);dsplat=[d for d in ds if ('/iOS/' in d['asset'])==('/iOS/' in v['asset'])]
   f.update(v);f['display']=dsplat;f['aligned']=v['value_key']==k;f['guid_match']=any(d['guid']==f['meta_guid'] for d in dsplat) and bool(f['meta_guid']);rr.append(f)
  base=[r for r in rr if '/iOS/' not in r['asset']]
  issues=[]
  if not ds:issues.append('未注册Display')
  if not ps:issues.append('未登记运行路径')
  for r in rr:
   if not r['exists']:issues.append('路径无文件')
   if not r['guid_match']:issues.append('GUID不对应')
   if not r['aligned']:issues.append('路径下标错位')
  export=any(d['export']=='1' for d in ds)
  if export and k not in self.const:issues.append('代码常量缺失')
  return {'dk':k,'display':ds,'paths':rr,'const':k in self.const,'whitelist':k in self.whitelist,'issues':sorted(set(issues)),'ok':bool(ds and base and not issues)}
 def run(self):
  a=self.one('ActvOnline__ActvOnline',range(10072106,10072112));fishing=[r for r in a if r['_id']!='10072110']
  itemids={'5302004','1249','180112'};rewardids=set();packids=set();rankids=set()
  for r in fishing:
   for k in ['ActivityBoundPacks']:packids|=nums(r.get(k))
   rankids|=nums(r.get('RankID'))
  names=[p[len('gdconfig/tsv/'):-4] for p in self.s.tree if p.startswith('gdconfig/tsv/ActvFishingGame') and p.endswith('.tsv')]
  for n in names:
   rs=self.select(n,lambda r:True)
   for r in rs:
    itemids|=nums(r.get('ItemID'))
    for k,v in r.items():
     if 'Reward' in k and k!='RewardOutcomeJson':rewardids|=nums(v)
     if k in ['BaitItemID','AssistanceItemID','FishCoinItemID','BaitID','AssistanceID','FishCoinID']:itemids|=nums(v)
    if n.endswith('OrderRule'):
     itemids|={v for v in nums(r.get('RewardOutcomeJson')) if len(v)>3}
     if r.get('RuleKind')=='PIGGY_TIER':packids|=nums(r.get('RandomWeight'))
    if n.endswith('Rank'):
     rankids.add(r['_id'])
     for rr in self.one('Rank__RankRewardSlotCfg',nums(r.get('RewardSlotIDs'))):rewardids|=nums(rr.get('RewardID'))
  # Reference IDs in main cfg, regardless exact field naming
  cfg=self.table('ActvFishingGameCfg__ActvFishingGameCfg')
  for r in cfg:
   for k,v in r.items():
    if 'Item' in k:itemids|=nums(v)
  bp=self.one('ActvBattlePassScore__BattlePassScore',['9203'])
  for r in bp:
   packids|=nums(r.get('Pack'))
   group=nums(r.get('RewardGroup'))
   for rr in self.select('ActvBattlePassScore__BattlePassScoreReward',lambda x:x.get('Group') in group):
    for k in ['FreeReward','AdvanceReward','SuperReward']:rewardids|=nums(rr.get(k))
  for r in self.select('ActvExchange__ActvExchange',lambda r:r.get('ContentID')=='8502'):
   itemids|=nums(r.get('ChangeItem'))|nums(r.get('NeedItem'))
  for r in self.select('ActvTask__ActvTask',lambda r:r.get('ContentID')=='34304'):rewardids|=nums(r.get('Reward'))
  for r in self.one('ActvPuzzle__ActvPuzzle',['1846']):
   rewardids|=nums(r.get('RewardGroup'))
  for r in self.one('Pack__ChainPack',['960']):packids|=nums(r.get('PackList'))|nums(r.get('CustomParameters'))
  for r in self.select('Pack__AchievePack',lambda r:any(x in str(r.get('TriggerParameter','')) for x in ['10072106','21219100'])):packids|=nums(r.get('PackList'))
  for r in self.one('Pack__Pack',packids):rewardids|=nums(r.get('Content'))
  rankids.discard('0')
  for r in self.one('Rank__RankCfg',rankids):
   for rr in self.one('Rank__RankRewardSlotCfg',nums(r.get('RewardSlotIDs'))):rewardids|=nums(rr.get('RewardID'))
  reward_seen=set()
  for depth in range(8):
   pending=rewardids-reward_seen
   if not pending:break
   reward_seen|=pending
   for r in self.select('Reward__Reward',lambda r:r.get('RewardID') in pending):
    if r.get('ItemType')=='3':rewardids|=nums(r.get('ItemID'))
    elif r.get('ItemType')=='1':itemids|=nums(r.get('ItemID'))
  items=self.one('Item__Item',itemids)
  titleids=set();frameids=set()
  for r in items:
   if r.get('UseEffect')=='18':titleids|=nums(r.get('UseParameter'))
   if r.get('UseEffect')=='4':frameids|=nums(r.get('UseParameter'))
  self.one('PlayerTitle__PlayerTitle',titleids|{'331','332','333'})
  self.one('Personalize__PersonalizeAvatarFrameCfg',frameids)
  self.one('Ship__ShipSkin',range(31,37));self.one('Ship__ShipSkinSuit',['1002']);self.one('UnitTroop__UnitConfigTroop',['401028','401029','401030']);self.one('Skin__Skin',['1027']);
  self.one('Hero__HeroSkin',['102004']);self.one('HeroClubInteract__HeroClubInteract',['66','20'])
  self.one('MemorialCard__MemorialCard',['101'])
  self.select('MemorialCard__MemorialCardLevel',lambda r:r.get('Group')=='1033' or r.get('CardID')=='101')
  self.select('Dialogue__Dialogue',lambda r:len(r['_id'])==7 and r['_id'].startswith(('10101','10102')))
  self.one('Audio__AudioList',range(100144,100169))
  for n,rs in self.selected.items():
   if n=='ActvOnline__ActvOnline':rs={k:v for k,v in rs.items() if k!='10072110'}
   for r in rs.values():self.extract(r,n+':'+str(r['_line'])+'#'+r['_id'])
  # All directly referenced DK/path/text resources in focused fishing runtime code.
  codes={}
  for p in self.s.tree:
   if p.endswith('.cs') and (p.startswith('client/Assets/Scripts/UI/Actv/FishingGame/') or ('FishingGame' in p.rsplit('/',1)[-1] and p.startswith(('client/Assets/Scripts/Utils/','client/Assets/Scripts/Audio/','client/Assets/Scripts/UI/Actv/','client/Assets/Scripts/UI/FishingGame/')))):
    t=self.s.text(p);codes[p]=self.s.tree[p]
    for i,l in enumerate(t.splitlines(),1):
     if l.lstrip().startswith('//'):continue
     why=p+':'+str(i)
     for k in re.findall(r'\bDK_\w+',l):self.adddk(k,why)
     for x in re.findall(r'"(Assets/Res/[^"{}]+\.[A-Za-z0-9]+)"',l):self.direct['client/'+x].append(why)
     self.textkeys.update(re.findall(r'\b(?:Text|TXT)_\w+',l))
    out=ROOT/'source'/self.s.label/p;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(t,encoding='utf-8')
  # Exact HTML checklist DK/path coverage, even retired resource rows.
  skin=json.loads((ROOT/'skin_checklist.json').read_text(encoding='utf-8'))
  for table in skin['tables']:
   for r in table['rows']:
    txt=' '.join(r['cells']);why='皮肤HTML表'+str(table['table'])+'行'+str(r['row'])
    for k in re.findall(r'\bDK_\w+',txt):self.adddk(k,why)
    for p in re.findall(r'client/Assets/[^\s；，、（()]+?\.(?:png|jpg|mp4|prefab|json|ogg)',txt):self.direct[p].append(why)
  for p in self.s.tree:
   if not p.endswith('.meta') and any(x in p for x in ['/HeroClubQte/102004/','/RoleF1020_102004_']):self.direct[p].append('102004命名加载资源')
  qte=self.s.text('client/Assets/Res/Audio/HeroClubQte/102004/RoleF1020_102004_interact_whisper_qte.json') or ''
  self.textkeys.update(re.findall(r'\b(?:Text|TXT)_\w+',qte))
  for p in self.s.tree:
   if p.startswith('client/Assets/Res/UI/Prefab/FishingGame/') and p.endswith('.prefab'):self.direct[p].append('钓鱼界面预制体')
  checks={k:self.checkdk(k) for k in sorted(self.dks)}
  direct={p:self.filecheck(p)|{'refs':v} for p,v in self.direct.items()}
  # TSV has 3 leading optional fields and language columns; keys can be aliases separated by |.
  raw=self.s.text('gdconfig/tsv/i18n/Text__Text.tsv');rr=list(csv.reader(io.StringIO(raw,newline=''),delimiter='\t'));langs=rr[0][3:20];texts={}
  for line,row in enumerate(rr[4:],5):
   if not row:continue
   vals=dict(zip(langs,row[3:20]))
   for k in row[0].split('|'):texts[k]={'line':line,'values':vals}
  # all FishingGame keys, explicit skin/club keys, text fields generated from selected rows
  keys=set(self.textkeys)|{k for k in texts if k.startswith('Text_FishingGame_')}
  for n,rs in self.selected.items():
   prefix=n.split('__')[-1]
   for r in rs.values():
    for field,val in r.items():
     if not isinstance(val,str) or not re.search('[\u4e00-\u9fff]',val) or field.startswith(('列','_')) or field=='备注':continue
     candidate='TXT_'+prefix+'_'+field+'_'+r['_id']
     if candidate in texts:keys.add(candidate)
  tc={}
  for k in sorted(keys):
   v=texts.get(k);missing=langs[:] if v is None else [l for l in langs if not v['values'].get(l,'').strip()]
   tc[k]={'exists':v is not None,'missing_languages':missing,'line':v['line'] if v else None,'cn':v['values'].get('cn') if v else None}
  out={'branch':self.s.label,'sha':self.s.sha,'selected_tables':self.selected,'dks':checks,'dk_references':dict(self.dks),'direct_paths':direct,'code_blobs':codes,'i18n':{'languages':langs,'checks':tc},'counts':{'dks':len(checks),'bad_dks':sum(not c['ok'] for c in checks.values()),'direct_paths':len(direct),'bad_direct':sum(not c['exists'] for c in direct.values()),'texts':len(tc),'bad_texts':sum(bool(c['missing_languages']) for c in tc.values())}}
  (ROOT/('scan_'+self.s.label+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
  print(self.s.label,out['counts']);print('BAD DKS',[(k,v['issues']) for k,v in checks.items() if not v['ok']][:20]);print('BAD TEXTS',[(k,v['missing_languages']) for k,v in tc.items() if v['missing_languages']][:30]);print('MISSING DIRECT',[p for p,v in direct.items() if not v['exists']]);self.s.close()
if __name__=='__main__':
 for label in ['df','audit']:Audit(label).run()
