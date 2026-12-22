"""仅在独立WT克隆二期并改两期阶段引用；保留非目标物理行原字节。"""
from pathlib import Path
import csv, io, json, hashlib, subprocess, sys, datetime

WT=Path(r'D:/X3Worktrees/bf-flashsale-p2-20261103')
OUT=Path(__file__).parent
BRANCH='feature/bf-flashsale-p2-stage-df11-20261103'
assert subprocess.check_output(['git','-C',str(WT),'branch','--show-current']).decode().strip()==BRANCH
proof=json.loads((OUT/'四分支建号预查.json').read_text(encoding='utf-8'))
assert proof['all_clear']
BASE=subprocess.check_output(['git','-C',str(WT),'rev-parse','HEAD']).decode().strip()
assert BASE==proof['result']['dev_festival_11']['sha']
TABLES={};PLAN={};ADDS={};CHANGES={}
def load(name):
 if name not in TABLES:
  p=WT/'gdconfig/tsv'/name;raw=p.read_bytes();lines=raw.decode('utf-8-sig').splitlines(keepends=True)
  rd=csv.reader(lines,delimiter='\t');rows=[];spans=[];last=0
  for row in rd:rows.append(row);spans.append((last,rd.line_num));last=rd.line_num
  TABLES[name]=(p,raw,lines,rows,spans)
  PLAN[name]={'sha256_before':hashlib.sha256(raw).hexdigest(),'new_rows':[],'changed_rows':[]}
 return TABLES[name]
def byid(name):
 rows=load(name)[3]
 return {r[0]:(r,dict(zip(rows[5],r))) for r in rows[6:] if r}
def clone(name,old,new,values):
 rows=load(name)[3];r,d=byid(name)[str(old)];assert str(new) not in byid(name)
 n=list(r);n[0]=str(new)
 for k,v in values.items():n[rows[5].index(k)]=str(v)
 ADDS.setdefault(name,[]).append(n)
 PLAN[name]['new_rows'].append({'from':str(old),'to':str(new),'changed_fields':values})
 return dict(zip(rows[5],n))
def modify(name,id,values):
 rows=load(name)[3];r,d=byid(name)[str(id)];n=list(r)
 for k,v in values.items():n[rows[5].index(k)]=str(v)
 CHANGES.setdefault(name,{})[str(id)]=n
 PLAN[name]['changed_rows'].append({'id':str(id),'old':{k:d[k] for k in values},'new':values})

stage_refs='8212201|8212202|8212203'
modify('ActvFlashSale__ActvFlashSale.tsv',8210,{'StageRewardIds':stage_refs})
clone('ActvOnline__ActvOnline.tsv',101049,101051,{
 '列1':'26黑五限时抢购第2期；计划11-28～29由运营控制；独立克隆101049，原钥匙两档改航海罗盘',
 'ContentID':'8212','TopResource':'1057'})
clone('ActvFlashSale__ActvFlashSale.tsv',8210,8212,{
 'PackGroup':'82121','StageRewardIds':stage_refs,
 '备注':'26黑五抢购第2期；UTC2/10/18各2小时，每场每档限1；独立实例；与首期共用黑五鉴赏箱3/6/10阶段；总窗运营控制'})
shelves=[d for r,d in byid('ActvFlashSale__ActvFlashSalePack.tsv').values() if d['Group']=='82101']
shelves.sort(key=lambda x:int(x['Sort']))
assert len(shelves)==9 and [int(x['Sort']) for x in shelves]==list(range(1,10))
rew=load('Reward__Reward.tsv')[3]
rewards=[dict(zip(rew[5],r)) for r in rew[6:] if r]
packmap={};rewardmap={};rowmap={};text_name_sources={};seq=16134000
for idx,s in enumerate(shelves):
 old=s['PackId'];new=str(211240+idx);packmap[old]=new;rewardmap[old]=new
 clone('ActvFlashSale__ActvFlashSalePack.tsv',s['Id'],821201+idx,{
  'Group':'82121','PackId':new,'备注':'26黑五抢购第2期，照首期'+s['Id']+'；价格/份数/限购原值'})
 _,p=byid('Pack__Pack.tsv')[old]
 name=p['Name'];text_source=old
 if old=='211201':name=byid('Pack__Pack.tsv')['211202'][1]['Name'];text_source='211202'
 if old=='211204':name=byid('Pack__Pack.tsv')['211205'][1]['Name'];text_source='211205'
 text_name_sources[new]=text_source
 clone('Pack__Pack.tsv',old,new,{'列1':'26黑五抢购第2期，克隆'+old,'Content':new,'Name':name})
 source_rewards=[x for x in rewards if x['RewardID']==p['Content']]
 for x in source_rewards:
  vals={'RewardID':new,'DisplayOrder':str(seq),'列2':'26黑五抢购第2期-克隆'+x['ID']}
  if x['ItemID']=='1242':
   assert (old,x['MinNum']) in [('211201','25'),('211204','500')]
   vals.update(ItemID='1057',MinNum='12' if old=='211201' else '250',列1='航海罗盘；同抢购500钥匙:250罗盘；低档12.5向下取12（-4%）')
  clone('Reward__Reward.tsv',x['ID'],seq,vals);rowmap[x['ID']]=str(seq);seq+=1
assert seq==16134025
source_stage=next(x for x in rewards if x['RewardID']=='302' and x['ItemType']=='1' and x['ItemID']=='1002')
stages=[]
for i,(item,group,minimum,normal,old_gem) in enumerate([
 ('230012','8212201',40,80,20),('230013','8212202',200,400,100),('230016','8212203',1000,2000,500)]):
 clone('Reward__Reward.tsv',source_stage['ID'],16134025+i,{
  'RewardID':group,'ItemID':item,'MinNum':'1','列1':['感恩鉴赏宝箱·蓝','感恩鉴赏宝箱·紫','感恩鉴赏宝箱·橙'][i],
  '列2':'黑五抢购两期专属'+str([3,6,10][i])+'份阶段奖；最低在售钻石价'+str(minimum)+'≥原'+str(old_gem),
  'DisplayOrder':str(16134025+i)})
 stages.append({'threshold':[3,6,10][i],'reward_group':group,'item':item,'count':1,'minimum_diamond_price':minimum,'normal_diamond_price':normal,'old_diamonds':old_gem})
cash=[packmap[x['PackId']] for x in shelves if x['PriceType']=='1']
assert len(cash)==8
for aid in range(100652,100657):
 _,a=byid('ActvOnline__ActvOnline.tsv')[str(aid)];ids=a['RechargePointPackWhitelist'].split('|')
 assert not set(ids)&set(cash)
 modify('ActvOnline__ActvOnline.tsv',aid,{'RechargePointPackWhitelist':'|'.join(ids+cash)})

txt='i18n/Text__Text.tsv';tr=load(txt)[3]
aliases={k:r for r in tr if r for k in r[0].split('|')}
def textcopy(oldkey,newkey):
 assert oldkey in aliases and newkey not in aliases
 r=list(aliases[oldkey][:19]);r[0]=newkey;r[2]=''
 assert len(r)==19 and all(r[3:19])
 ADDS.setdefault(txt,[]).append(r)
 PLAN[txt]['new_rows'].append({'from':oldkey,'to':newkey,'changed_languages':False})
textcopy('TXT_ActvOnline_ActvName_101049','TXT_ActvOnline_ActvName_101051')
textcopy('TXT_ActvOnline_ActvDesc_101049','TXT_ActvOnline_ActvDesc_101051')
for new,old in text_name_sources.items():textcopy('TXT_Pack_Name_'+old,'TXT_Pack_Name_'+new)
def encode(row):
 buf=io.StringIO(newline='');csv.writer(buf,delimiter='\t',lineterminator='\n').writerow(row);return buf.getvalue()
for name,(p,raw,lines,rows,spans) in TABLES.items():
 if not ADDS.get(name) and not CHANGES.get(name):continue
 change=CHANGES.get(name,{})
 pieces=[encode(change[row[0]]) if i>=6 and row and row[0] in change else ''.join(lines[a:b]) for i,(row,(a,b)) in enumerate(zip(rows,spans))]
 text=''.join(pieces)
 if not text.endswith('\n'):text+='\n'
 text+=''.join(encode(row) for row in ADDS.get(name,[]))
 target=text.encode('utf-8');assert p.read_bytes()==raw
 PLAN[name]['sha256_after']=hashlib.sha256(target).hexdigest()
 if '--apply' in sys.argv:p.write_bytes(target)
plan={'at':datetime.datetime.now().astimezone().isoformat(),'base':BASE,'branch':BRANCH,'worktree':str(WT),'tables':PLAN,'applied':'--apply' in sys.argv,
 'packmap':packmap,'reward_group_map':rewardmap,'reward_row_map':rowmap,'cash_whitelist_additions':cash,'new_stages':stages,
 'stage_total_minimum_diamonds':sum(x['minimum_diamond_price'] for x in stages),'stage_total_normal_diamonds':sum(x['normal_diamond_price'] for x in stages),
 'dates':'首期11-14～15，二期11-28～29；不写绝对配置日期，不操作iGame',
 'default_candidate':'航海罗盘1057：25钥匙等比例12.5取12(-4%)，500钥匙取250；低档保守向下，不额外编价补钻',
 'duplicate_sku_effect':'二期211246与211248高档同为250罗盘，分别限1，合计500；相较原高档罗盘250增加250，价格/各SKU限购未变'}
(OUT/('apply_plan.json' if plan['applied'] else 'dry_run_plan.json')).write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'applied':plan['applied'],'files':list(PLAN),'new_rows':{k:len(v['new_rows']) for k,v in PLAN.items()},'packmap':packmap,'stages':stages},ensure_ascii=False))
