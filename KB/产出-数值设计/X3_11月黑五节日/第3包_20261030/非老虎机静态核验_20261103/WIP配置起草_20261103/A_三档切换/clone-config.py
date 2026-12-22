from pathlib import Path
import csv,io,json,subprocess,hashlib
W=Path(r'D:\X3Worktrees\bf-special-three-periods-20261103');O=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\非老虎机静态核验_20261103\WIP配置起草_20261103\A_三档切换')
assert subprocess.check_output(['git','branch','--show-current'],cwd=W,text=True).strip()=='feature/bf-special-three-periods-20261103'
gate=json.loads((O/'four-branch-ids.json').read_text());assert not gate['collisions']
class Table:
 def __init__(self,name):
  self.p=W/'gdconfig/tsv'/name;self.raw=self.p.read_bytes();self.s=self.raw.decode('utf-8-sig');self.lines=self.s.splitlines(keepends=True);self.records=[]
  reader=csv.reader(io.StringIO(self.s),delimiter='\t');start=0
  for row in reader:self.records.append((start,reader.line_num,row));start=reader.line_num
  self.h=next(i for i,(_,_,r) in enumerate(self.records) if r and r[0]=='ID');self.heads=self.records[self.h][2];self.rows={r[0]:r for _,_,r in self.records[self.h+1:] if r and r[0]};self.edits={};self.add=[]
 def get(self,id):return dict(zip(self.heads,self.rows[str(id)]))
 def clone(self,id,new,**changes):
  d=self.get(id);d.update(changes);d['ID']=str(new);assert str(new) not in self.rows;row=[d.get(k,'') for k in self.heads];self.add.append(row);return d
 def save(self):
  def ser(row):
   b=io.StringIO();csv.writer(b,delimiter='\t',lineterminator='\n').writerow(row);return b.getvalue()
  out=[]
  for a,b,row in self.records:out.append(ser(self.edits[row[0]]) if row and row[0] in self.edits else ''.join(self.lines[a:b]))
  s=''.join(out)
  if s and not s.endswith('\n'):s+='\n'
  s+=''.join(ser(row) for row in self.add);self.p.write_bytes((b'\xef\xbb\xbf' if self.raw.startswith(b'\xef\xbb\xbf') else b'')+s.encode('utf-8'))
  return {'added':[r[0] for r in self.add],'modified':list(self.edits),'sha256':hashlib.sha256(self.p.read_bytes()).hexdigest()}
pack=Table('Pack__Pack.tsv');chain=Table('Pack__ChainPack.tsv');ao=Table('ActvOnline__ActvOnline.tsv');reward=Table('Reward__Reward.tsv')
periods=[('海妖',['2810063','2810039','2810064']),('英雄',['2810003','2810004','2810005']),('船只',['2810027','2810059','2810060'])]
summary=[];newtext={};rowID=16135000
for p,(theme,sources) in enumerate(periods):
 ids=[];name=pack.get(sources[0])['Name']
 for t,src in enumerate(sources):
  idx=p*3+t;new=3735001+idx;rid=826735+idx;source=pack.get(src);ids.append(str(new))
  mechanics=pack.get(2081001)
  newrow=pack.clone(2081001,new,Price=source['Price'],Content=str(rid),GuildGift=source['GuildGift'],Name=source['Name'],Desc='',Tag=source['Tag'],PlayerLv=source['PlayerLv'],**{'列1':f'3735黑五{theme}期-自由切档-克隆{src}'})
  sourceReward=source['Content'];members=[]
  for old in reward.rows.values():
   if old[reward.heads.index('RewardID')]==sourceReward:
    d=reward.clone(old[0],rowID,RewardID=str(rid),DisplayOrder=str(rowID));members.append({k:d[k] for k in ['ItemType','ItemID','MinNum','MaxNum','DropType','DropPara']});rowID+=1
  assert members
  newtext[f'TXT_Pack_Name_{new}']=f'TXT_Pack_Name_{src}';newtext[f'TXT_Pack_Tag_{new}']=f'TXT_Pack_Tag_{src}'
  summary.append({'theme':theme,'source_pack':src,'new_pack':new,'price':source['Price'],'source_count':source['BuyCount'],'new_count':'1/day','guild_gift':source['GuildGift'],'source_reward':sourceReward,'reward':rid,'members':members})
 cid=950+p;aid=106150+p
 chain.clone(920,cid,Name=name,PackList='|'.join(ids),CustomParameters='5|0|0|0|2',TimeCycle='',MainBtn='',**{'备注':f'3735黑五{theme}期；三档切换，按历史现金购买次数默认；无全购，无英雄自选'})
 ao.clone(106113,aid,ActvName=name,ActvDesc='',ContentID=str(cid),ChainPackID=str(cid),PackDailyRefresh='1',DailyPopup='1',TimeController='0',ActvRule='',MailID='101109',**{'列1':f'3735-{theme}期-绝对窗口由iGame控制'})
 newtext[f'TXT_ChainPack_Name_{cid}']=f'TXT_Pack_Name_{sources[0]}'
 newtext[f'TXT_ActvOnline_ActvName_{aid}']=f'TXT_Pack_Name_{sources[0]}'
for id in range(100652,100657):
 d=ao.get(id);old=d['RechargePointPackWhitelist'].split('|');assert not set(old)&{str(i) for i in range(3735001,3735010)};d['RechargePointPackWhitelist']='|'.join(old+[str(i) for i in range(3735001,3735010)]);ao.edits[str(id)]=[d.get(k,'') for k in ao.heads]
# Append translation aliases using existing 16-language rows; do not load the 60 MB table wholesale.
text=W/'gdconfig/tsv/i18n/Text__Text.tsv';sources={}
with text.open(encoding='utf-8-sig',newline='') as f:
 for row in csv.reader(f,delimiter='\t'):
  if row:
   keys=set(row[0].split('|'))
   assert not keys.intersection(newtext), 'translation key collision'
   for key in set(newtext.values()).intersection(keys):sources[key]=row
assert set(sources)==set(newtext.values()),set(newtext.values())-set(sources)
translations=[]
for src in sources:
 keys=[key for key,source in newtext.items() if source==src];row=sources[src].copy();assert len(row)>=19 and all(row[3:19]),src;row[0]='|'.join(keys);row[1]='复用现役16语种';row[2]='';translations.append(row)
changes={str(t.p.relative_to(W)):t.save() for t in [pack,chain,ao,reward]}
with text.open('a',encoding='utf-8',newline='') as f:csv.writer(f,delimiter='\t',lineterminator='\n').writerows(translations)
result={'base':subprocess.check_output(['git','rev-parse','HEAD'],cwd=W,text=True).strip(),'changes':changes,'packs':summary,'text_alias_count':len(newtext),'text_rows':len(translations),'reward_row_last':rowID-1}
(O/'config-clone-proof.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print('cloned',len(summary),'packs',rowID-16135000,'reward rows; text aliases',len(newtext))
