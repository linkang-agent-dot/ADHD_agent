"""Owned slot numeric v1, raw-record preservation and an auditable pending plan."""
import csv,io,json,hashlib,subprocess,sys
from collections import Counter
from pathlib import Path
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';E.mkdir(exist_ok=True)
BASE='44ab0baacaa8875b9c6f7a45b32e8e61f51dde13';TARGET='3632a379b6e160a12cc19377ee3330d533cc080b'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def digest(b):return hashlib.sha256(b).hexdigest()
class Table:
 def __init__(self,raw):
  self.raw=raw;lines=raw.decode('utf-8-sig').splitlines(keepends=True);reader=csv.reader(lines,delimiter='\t');self.rows=[];self.records=[];last=0
  for row in reader:self.rows.append(row);self.records.append(''.join(lines[last:reader.line_num]));last=reader.line_num
  self.h=self.rows[5];self.ids={r[0]:i for i,r in enumerate(self.rows) if i>=6 and r and r[0]}
  self.duplicates={k for k,v in Counter(r[0] for r in self.rows[6:] if r and r[0]).items() if v>1}
 def get(self,k):return dict(zip(self.h,self.rows[self.ids[str(k)]]))
 def select(self,col,v):return [self.get(k) for k,i in self.ids.items() if self.rows[i][self.h.index(col)]==str(v)]
 def update(self,k,**vals):
  i=self.ids[str(k)];r=self.rows[i].copy()
  for a,b in vals.items():assert a in self.h,a;r[self.h.index(a)]=str(b)
  if r!=self.rows[i]:self.rows[i]=r;self.records[i]=self.encode(r)
 def add(self,d):
  k=str(d[self.h[0]]);assert k not in self.ids,k;r=['']*len(self.h)
  for a,b in d.items():assert a in self.h,a;r[self.h.index(a)]=str(b)
  if self.records and not self.records[-1].endswith('\n'):self.records[-1]+='\n'
  self.ids[k]=len(self.rows);self.rows.append(r);self.records.append(self.encode(r))
 def encode(self,row):
  s=io.StringIO();csv.writer(s,delimiter='\t',lineterminator='\n').writerow(row);return s.getvalue()
 def bytes(self):return (b'\xef\xbb\xbf' if self.raw.startswith(b'\xef\xbb\xbf') else b'')+''.join(self.records).encode('utf-8')

def upgrade_tsv():
 paths=[p for p in git('diff','--name-only',BASE,TARGET).decode().splitlines() if p.endswith('.tsv')]
 outputs={};audit=[];conflicts=[]
 for p in paths:
  dest=W/p;old=dest.read_bytes();b=Table(git('show',BASE+':'+p));t=Table(git('show',TARGET+':'+p));c=Table(old)
  assert b.h==t.h==c.h,p
  changes=[]
  for k in sorted(set(b.ids)|set(t.ids)):
   br=b.get(k) if k in b.ids else None;tr=t.get(k) if k in t.ids else None
   if br==tr:continue
   assert k not in b.duplicates|t.duplicates|c.duplicates,('Changed duplicate key',p,k)
   cr=c.get(k) if k in c.ids else None
   if cr==tr:continue
   if br is None:
    if cr is None:c.add(tr);changes.append([k,'insert'])
    else:conflicts.append([p,k,'new row collision'])
   elif tr is None:
    if cr==br:
     i=c.ids.pop(k);c.rows[i]=[];c.records[i]='';changes.append([k,'upstream deletion; local unchanged from base'])
    else:conflicts.append([p,k,'upstream deletion overlaps local modification'])
   elif cr is None:conflicts.append([p,k,'local missing'])
   else:
    for field in b.h:
     if br[field]==tr[field] or cr[field]==tr[field]:continue
     if cr[field]!=br[field]:conflicts.append([p,k,field,br[field],cr[field],tr[field]])
     else:c.update(k,**{field:tr[field]});changes.append([k,field])
  outputs[p]=c.bytes();audit.append({'path':p,'before':digest(old),'after':digest(outputs[p]),'changes':changes})
 (E/'baseline_tsv_plan.json').write_text(json.dumps({'base':BASE,'target':TARGET,'audit':audit,'conflicts':conflicts},ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({'tables':len(paths),'conflicts':conflicts},ensure_ascii=False))
 if conflicts:return
 if '--apply-baseline' in sys.argv:
  for p,raw in outputs.items():
   dst=W/p;backup=E/'baseline_before'/p;backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(dst.read_bytes());dst.write_bytes(raw)
  print('BASELINE_TSV_APPLIED')

def numeric_plan():
 assert git('branch','--show-current').decode().strip()=='work/bf-slot-df-b776-20261105'
 tables={};before={}
 def tab(name):
  if name not in tables:
   p=W/'gdconfig/tsv'/f'{name}.tsv';before[name]=p.read_bytes();tables[name]=Table(before[name])
  return tables[name]
 def clone(name,source,new,**vals):
  t=tab(name);d=t.get(source);d.update({k:str(v) for k,v in vals.items()});d[t.h[0]]=str(new);t.add(d)
 def rw(group,entries):
  t=tab('Reward__Reward');assert not t.select('RewardID',group),group
  for j,(item,qty,*weight) in enumerate(entries):
   t.add(dict(ID=max(int(k) for k in t.ids if k.isdigit())+1,RewardID=group,ItemType=1,ItemID=item,MinNum=qty,DropType=2 if weight else 1,DropPara=weight[0] if weight else 10000,DisplayOrder=j+1))
 # Entry currency is distinct from all previous festival balances. No shared old medals.
 items=tab('Item__Item');items.update('3791001',Desc='星璃老虎机专用入场币，每枚转动一次。活动结束后每枚回收为1钻石。',ObtainID='103791')
 clone('Item__Item','1243','3791002',Name='星璃纪念勋章',Desc='转动星璃老虎机获得，可在星璃兑换商店兑换道具。活动结束后每枚回收为1钻石。',IsCount=1,ObtainID='103793')
 clone('Item__Item','4302','3791003',Name='星璃勋章宝箱',Desc='使用后随机获得5、10或20枚星璃纪念勋章，概率分别为70%、25%、5%。',Type=20,UseType=3,UseEffect=2,UseParameter='379701',DK_Icon='DK_icon_item_growthbox_select',ObtainID='103791')
 clone('Item__Item','3791001','3791004',Name='星璃美酒双倍券',Desc='活动期间购买指定19.99美元美酒礼包时使用，异国美酒由10瓶增至20瓶，不加倍钻石、VIP点数或老虎机币。活动结束后失效。',ObtainID='103791')
 rw(379701,[(3791002,5,7000),(3791002,10,2500),(3791002,20,500)])
 # 216 joint symbol weights unchanged. Each pair/triple maps to a real item bundle.
 mapping={(0,1):(3791002,2),(1,2):(3791003,1),(1,3):(3791003,2),(2,2):(19003,1),(2,3):(19003,3),(3,2):(4302,1),(3,3):(4302,2),(4,2):(3791002,8),(4,3):(3791002,20),(5,2):(52003,1),(5,3):(52003,2),(6,2):(3791002,2),(6,3):(3791002,6)}
 groups={}
 for j,(kind,entry) in enumerate(mapping.items()):groups[kind]=379201+j;rw(379201+j,[entry])
 rewards=tab('ActvSlotMachineReward__ActvSlotMachineReward')
 print('SLOT_REWARD_HEADER',rewards.h)
 for k in list(rewards.ids):
  d=rewards.get(k);symbols=[int(z) for z in d['Symbols'].replace('|',',').split(',')];c=Counter(symbols);same=max(c.values());kind=(0,1) if same==1 else (next(s for s,n in c.items() if n==same),same)
  rewards.update(k,RewardID=groups[kind])
 tab('ActvSlotMachine__ActvSlotMachine').update('103791',ScoreByResult='1,1,1',SymbolItems='3791003,19003,4302,3791002,52003,3791002',PreviewItems='5304403,5304405,5304412,1230')
 # Stages count consumed coins, independent of random results or redemption spending.
 stages=[(25,[(3791002,5)]),(125,[(19003,1)]),(250,[(3791002,25)]),(500,[(3791002,25),(3791004,1)]),(1000,[(19003,2)]),(2000,[(3791002,50)]),(2500,[(5304403,1)]),(3000,[(3791002,75)]),(4000,[(5304405,1)])]
 for j,(gate,entries) in enumerate(stages):rw(379301+j,entries);tab('ActvTask__ActvTask').update(37910101+j,Count=gate,Reward=379301+j)
 daily=tab('ActvSlotMachineDailyTask__ActvSlotMachineDailyTask')
 for j,(k,goal,amount) in enumerate(zip(sorted(daily.ids,key=int),[1,3,3,2,2,2],[2,2,4,4,5,8])):rw(379401+j,[(3791002,amount)]);daily.update(k,Target=goal,RewardID=379401+j)
 # Exactly the current box shop structure: item quantities/prices/caps/labels are cloned.
 shop=tab('ActvExchange__ActvExchange');sources=shop.select('ContentID','1357');assert len(sources)==15
 for j,d in enumerate(sources):
  dest=3791001+j;values={**d,'ID':str(dest),'ContentID':'103791','NeedItem':'3791002'}
  if d['ID']=='135702':values.update(ChangeItem='5304412',道具名='魔法女神赫卡忒·主题头像框')
  if str(dest) in shop.ids:shop.update(dest,**{a:b for a,b in values.items() if a!='ID'})
  else:shop.add(values)
 # Rank only supreme; score is consumed coins, cross-server group rank with 2500 qualification.
 rank=tab('Rank__RankCfg');rank.update('103791',RankType=12,MaxRankSize=100,MailMaxRankNum=100,RankCondition=2500)
 ranges=[(1,1,20,82046),(2,2,15,82047),(3,3,10,82047),(4,10,8,82048),(11,20,4,None),(21,30,3,None),(31,50,2,None),(51,100,1,None)]
 slots=tab('Rank__RankRewardSlotCfg')
 for j,(lo,hi,tokens,title) in enumerate(ranges):
  entries=[(52003,tokens)]
  if lo<=20:entries.insert(0,(5304411,1))
  if title:entries.append((title,1))
  rw(379501+j,entries);slots.update(37910101+j,RankSlotBegin=lo,RankSlotEnd=hi,RewardID=379501+j)
 # Standard sequential daily-refresh chain. Costs must use legal daily prefixes.
 packs=tab('Pack__Pack');packids=[]
 offers=[('',1,1,0),('105',25,1,2500),('107',50,1,5000),('111',100,1,10000),('116',250,1,25000),('115',500,2,50000),('111',0,1,10000)]
 for j,(price,coins,cap,gems) in enumerate(offers):
  pack=3791100+j;group=379601+j;entries=[]
  if coins:entries.append((3791001,coins))
  if gems:entries.extend([(1002,gems),(2022,int(gems/100))])
  if j==6:entries.append((7002,10))
  rw(group,entries);clone('Pack__Pack','212140' if price else '212139',pack,Price=price,Content=group,BuyCount=cap,Name='星璃美酒礼包' if j==6 else ('星璃每日免费币' if not price else '星璃老虎机币礼包'),Tag='',GuildGift='',列1='老虎机数值v1；顺序连锁逐档购买，每日限购')
  packids.append(pack)
 clone('Pack__ChainPack','719','3791',Name='星璃老虎机每日礼包',PackList='|'.join(map(str,packids)),备注='数值v1，现役顺序连锁逐档购买；每日刷新；美酒支持指定双倍券')
 ao=tab('ActvOnline__ActvOnline');ao.update('103791',CrossServerRank=1,ChainPackID=3791,PackDailyRefresh=1,TopResource='3791001|3791002',ItemRecycle='3791001,2100|3791002,2100|3791003,2100',ActvDesc='消耗老虎机币赢取奖励，累计2500/4000枚领取星璃普通/私密皮肤；至尊皮肤仅由积分榜前20名获得。')
 ao.update('103793',TopResource='3791002',ItemRecycle='')
 tab('Hero__HeroSkin').update('104405',IsHide=0)
 # Remove misleading old channel text; localization is generated separately before export.
 items.update('5304412',ObtainTips='通过星璃老虎机兑换商店获取')
 # Production coupon data uses the already generated official schema.
 coupon='ActvGiftCoupon__ActvGiftCoupon';before[coupon]=b'';tables[coupon]=Table((W/'gdconfig/schemas/gift_coupon/ActvGiftCoupon.tsv.schema').read_bytes())
 tables[coupon].add(dict(ID=3791,ActivityCfgID=103791,CouponItemID=3791004,PriceDollar=1999,PackIDs=3791106,BonusItemIDs=7002,Multiplier=2))
 # W3 cross-module sources: clone reward groups to avoid changing earlier festival owners.
 rw(379801,[(3791001,1,7500),(3791001,2,2500)]);rw(379802,[(3791001,6,7500),(3791001,7,2500)])
 visit=tab('ActvVisitPack__ActvVisitPack');visit.update('5610',InvationReward=379801,StageReward=3791)
 vr=tab('ActvVisitPack__ActvVisitPackReward')
 for j,d in enumerate(vr.select('RewardGroup','10')):
  clone('ActvVisitPack__ActvVisitPackReward',d['ID'],3791201+j,RewardGroup=3791,Reward=379802)
 rw(379803,[(3791001,75),(52003,5)]);packs.update('19406',Content=379803)
 for j,(pid,coins,gems) in enumerate([(211241,25,3125),(211242,100,12500),(211246,500,62500),(211248,500,62500)]):
  group=379811+j;vip={25:25,100:100,500:500}[coins]
  rw(group,[(3791001,coins),(4,gems),(2022,vip)])
  packs.update(pid,Content=group,Name='星璃老虎机币抢购礼包')
 # Immutable pending plan and snapshots precede all TSV writes.
 result=[]
 for n,t in tables.items():
  original=Table(before[n]) if before[n] else None;changed=[]
  for k in t.ids:
   if original is None or k not in original.ids:changed.append({'id':k,'insert':t.get(k)})
   elif t.rows[t.ids[k]]!=original.rows[original.ids[k]]:changed.append({'id':k,'fields':{a:v for a,v in t.get(k).items() if original.get(k).get(a)!=v}})
  assert not t.duplicates-(original.duplicates if original else set()),(n,'new duplicates')
  result.append({'table':n,'before_sha256':digest(before[n]),'after_sha256':digest(t.bytes()),'changes':changed})
 (E/'numeric_pending.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 print('NUMERIC_PLAN',[(x['table'],len(x['changes'])) for x in result])
 if '--apply-numeric' in sys.argv:
  for n,t in tables.items():
   p=W/'gdconfig/tsv'/f'{n}.tsv';assert (p.read_bytes() if p.exists() else b'')==before[n]
   saved=E/'numeric_before'/f'{n}.tsv';saved.parent.mkdir(parents=True,exist_ok=True);assert not saved.exists();saved.write_bytes(before[n]);p.write_bytes(t.bytes())
  print('NUMERIC_TSV_APPLIED')

if __name__=='__main__':
 if '--numeric' in sys.argv:numeric_plan()
 else:upgrade_tsv()
