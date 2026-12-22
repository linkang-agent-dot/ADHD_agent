"""Materialize an authorized local-only BP/recharge discussion variant.

Raw TSV records outside owned cells are retained. No UI/code, no push/deploy.
Two independent WTs keep the open v1 MR immutable. All new IDs are checked on
dev/master/dev_festival and the source candidate immediately before writing.
"""
from pathlib import Path
import csv,io,json,subprocess,re,hashlib,argparse
from collections import Counter
from replay_slot_config_mr import Records
from slot_bp_plan_model import PLANS,BP,LEVEL_COST
from slot_bp_source_audit import table as source_table
R=Path(__file__).resolve().parents[1];O=R/'外部供币_BP与累充_2039';BASE='1fd081fd97f1aa3d915ea59d645035434d4381d0'
LANGS=['cn','en','sp','fr','id','de','kr','zh','ru','ua','jp','it','pl','po','tr','th']
TITLES_BP=['星璃老虎机通行证','Celeste Slots Pass','Pase de tragamonedas de Celeste','Pass des machines à sous de Céleste','Pass Slot Celeste','Celeste-Slot-Pass','셀레스트 슬롯 패스','星璃老虎機通行證','Пропуск слотов Селесты','Перепустка слотів Селести','セレステのスロットパス','Pass slot di Celeste','Przepustka slotów Celeste','Passe de slots de Celeste','Celeste Slot Bileti','พาสสล็อตเซเลสต์']
TITLES_CUM=['星璃老虎机累充','Celeste Slots Recharge','Recarga de tragamonedas de Celeste','Recharge des machines à sous de Céleste','Isi Ulang Slot Celeste','Celeste-Slot-Aufladung','셀레스트 슬롯 충전','星璃老虎機累儲','Пополнение слотов Селесты','Поповнення слотів Селести','セレステのスロットチャージ','Ricarica slot di Celeste','Doładowanie slotów Celeste','Recarga de slots de Celeste','Celeste Slot Yüklemesi','เติมเงินสล็อตเซเลสต์']
BP_DESC=['消耗星璃老虎机币，解锁通行证奖励。','Spend Celeste Slot Tokens to unlock pass rewards.','Gasta fichas de tragamonedas de Celeste para desbloquear recompensas del pase.','Dépensez des jetons de machine à sous de Céleste pour débloquer les récompenses du pass.','Gunakan Token Slot Celeste untuk membuka hadiah pass.','Verbrauche Celeste-Slot-Marken, um Passbelohnungen freizuschalten.','셀레스트 슬롯 토큰을 사용해 패스 보상을 해제하세요.','消耗星璃老虎機幣，解鎖通行證獎勵。','Тратьте жетоны слотов Селесты, чтобы открывать награды пропуска.','Витрачайте жетони слотів Селести, щоб відкривати нагороди перепустки.','セレステのスロットコインを消費してパス報酬を解放しましょう。','Spendi gettoni slot di Celeste per sbloccare le ricompense del pass.','Wydawaj żetony slotów Celeste, aby odblokować nagrody przepustki.','Gaste fichas de slots de Celeste para desbloquear recompensas do passe.','Geçiş ödüllerini açmak için Celeste Slot Jetonlarını harca.','ใช้เหรียญสล็อตเซเลสต์เพื่อปลดล็อกรางวัลพาส']
CUM_DESC=['活动期间购买本期白名单礼包可累计充值积分，达标领取星璃老虎机币。','Buy eligible packs during the event to earn recharge points and claim Celeste Slot Tokens.','Compra paquetes válidos durante el evento para obtener puntos de recarga y fichas de tragamonedas de Celeste.','Achetez les packs éligibles pendant l’événement pour obtenir des points de recharge et des jetons de Céleste.','Beli paket yang memenuhi syarat selama acara untuk meraih poin isi ulang dan Token Slot Celeste.','Kaufe während des Events berechtigte Pakete, um Aufladepunkte und Celeste-Slot-Marken zu erhalten.','이벤트 기간 지정 패키지를 구매해 충전 포인트를 쌓고 셀레스트 슬롯 토큰을 받으세요.','活動期間購買本期白名單禮包可累計儲值積分，達標領取星璃老虎機幣。','Покупайте подходящие наборы во время события, чтобы копить очки пополнения и получать жетоны слотов Селесты.','Купуйте відповідні набори під час події, щоб накопичувати очки поповнення й отримувати жетони слотів Селести.','イベント中に対象パックを購入してチャージポイントを貯め、セレステのスロットコインを獲得しましょう。','Acquista pacchetti idonei durante l’evento per accumulare punti ricarica e ottenere gettoni slot di Celeste.','Kupuj kwalifikujące się pakiety podczas wydarzenia, aby zdobywać punkty doładowania i żetony slotów Celeste.','Compre pacotes elegíveis durante o evento para acumular pontos de recarga e resgatar fichas de slots de Celeste.','Etkinlikte uygun paketleri satın al, yükleme puanı biriktir ve Celeste Slot Jetonlarını al.','ซื้อแพ็กที่ร่วมรายการระหว่างกิจกรรมเพื่อสะสมแต้มเติมเงินและรับเหรียญสล็อตเซเลสต์']
SCORE_DESC=['每消耗1枚星璃老虎机币获得1积分','Earn 1 point for each Celeste Slot Token spent','Obtén 1 punto por cada ficha de tragamonedas de Celeste gastada','Gagnez 1 point par jeton de machine à sous de Céleste dépensé','Dapatkan 1 poin per Token Slot Celeste yang digunakan','Erhalte 1 Punkt pro verbrauchter Celeste-Slot-Marke','셀레스트 슬롯 토큰 1개 사용 시 1포인트 획득','每消耗1枚星璃老虎機幣獲得1積分','Получайте 1 очко за каждый потраченный жетон слотов Селесты','Отримуйте 1 очко за кожен витрачений жетон слотів Селести','セレステのスロットコインを1枚消費するごとに1ポイント獲得','Ottieni 1 punto per ogni gettone slot di Celeste speso','Zdobądź 1 punkt za każdy wydany żeton slotów Celeste','Ganhe 1 ponto por ficha de slots de Celeste gasta','Harcanan her Celeste Slot Jetonu için 1 puan kazan','รับ 1 แต้มต่อเหรียญสล็อตเซเลสต์ที่ใช้ 1 เหรียญ']

class Table(Records):
 def __init__(self,raw):super().__init__(raw);self.h=self.rows[5];self.index=self.ids()
 def get(self,k):return {c:v for c,v in zip(self.h,self.rows[self.index[str(k)]]) if c and not re.fullmatch('列[0-9]+',c)}
 def update(self,k,**vals):
  i=self.index[str(k)];r=self.rows[i].copy()
  for c,v in vals.items():
   j=self.h.index(c)
   while len(r)<=j:r.append('')
   r[j]=str(v)
  self.change(i,r)
 def add(self,d):
  d={c:v for c,v in d.items() if c and not re.fullmatch('列[0-9]+',c)}
  k=str(d[self.h[0]]);assert k not in self.index,k
  size=max([self.h.index(c) for c in d])+1;r=['']*size
  for c,v in d.items():r[self.h.index(c)]=str(v)
  self.index[k]=len(self.rows);self.append(r)
 def clone(self,k,new,**vals):
  row=self.get(k);row[self.h[0]]=str(new);row.update({k:str(v) for k,v in vals.items()});self.add(row)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--plan',choices=['A','B'],required=True);a=ap.parse_args();key=a.plan;p=PLANS[key];W=Path(f'D:/X3Worktrees/bf-slot-bp-cum-{key.lower()}-20261106')
 def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
 assert git('branch','--show-current').decode().strip()==f'draft/bf-slot-bp-cum-plan-{key.lower()}-20261106'
 assert git('rev-parse','HEAD').decode().strip()==BASE and not git('status','--porcelain').strip()
 out=O/f'方案{key}';out.mkdir(exist_ok=True);tabs={};before={}
 def tab(name):
  if name not in tabs:
   path=W/'gdconfig/tsv'/f'{name}.tsv';raw=path.read_bytes();before[name]=hashlib.sha256(raw).hexdigest();tabs[name]=Table(raw)
  return tabs[name]
 cum_ids=[str(37930101+i) for i in range(len(p['cum_points']))]
 wanted={'ActvOnline__ActvOnline':['103794','103795'],'ActvBattlePassScore__BattlePassScore':['3792'],'ActvBattlePassScore__BattlePassScoreReward':[str(379200+i) for i in range(1,21)],'ActvTask__ActvTask':cum_ids,'Pack__Pack':['3791201','3791202'],'ItemObtain__ItemObtain':['965209','965210'],'ActvScore__ActvScoreTask':['3791'],'RuleTips__RuleTips':['379210','379211']}
 reward_groups=set(str(x) for x in range(3798101,3798161))|set(str(3799101+i) for i in range(len(cum_ids)))
 collision=[];refs=['origin/dev','origin/master','origin/dev_festival',BASE];refshas={ref:git('rev-parse',ref).decode().strip() for ref in refs}
 for ref in refs:
  for name,ids in wanted.items():
   hit=set(ids)&set(source_table(name,ref));assert not hit,(ref,name,hit);collision.append([ref,name,sorted(ids),[]])
  rr=source_table('Reward__Reward',ref);assert not any(r['RewardID'] in reward_groups for r in rr.values())
  lv=source_table('ActvBattlePassScore__BattlePassScoreReward',ref);assert not any(r['Group']=='3792' for r in lv.values())
 # Reward sequences are new on all three branches, not merely the WT baseline.
 seq=max(int(k) for ref in refs for k in source_table('Reward__Reward',ref) if k.isdigit())+1;initial_seq=seq
 rw=tab('Reward__Reward')
 def new_reward(group,source,track=None,level=0):
  nonlocal seq
  rows=[r for r in rw.rows[6:] if r and len(r)>1 and r[1]==str(source)]
  assert rows,(group,source)
  coin_written=False;order=0
  for row in rows:
   if dict(zip(rw.h,row)).get('ItemID')=='1242' and coin_written:continue
   order+=1
   d=dict(zip(rw.h,row));d.update(ID=str(seq),RewardID=str(group),DisplayOrder=str(order))
   if d.get('ItemID')=='1242':
    q=BP[track][level]
    if not q:continue
    d['ItemID']='3791001';d['MinNum']=str(q);coin_written=True
   rw.add(d);seq+=1
 bp=tab('ActvBattlePassScore__BattlePassScore');bp.clone('2269','3792',**{'备注':f'星璃老虎机BP-方案{key}独立草案；不共享旧期内容','TaskID':'3791','Pack':'3791201|3791202','RewardGroup':'3792','BuyLv':'0','ScoreMode':'1'})
 source_levels=sorted([r for r in tab('ActvBattlePassScore__BattlePassScoreReward').rows[6:] if r and r[1]=='175'],key=lambda r:int(r[2]))
 levels=tab('ActvBattlePassScore__BattlePassScoreReward')
 for i,row in enumerate(source_levels):
  d=dict(zip(levels.h,row));d.update(ID=str(379201+i),Group='3792',Level=str(i+1),Count=str(LEVEL_COST[i]),UpgradePrice='1500')
  for track,col,offset in [('free','FreeReward',0),('advance','AdvanceReward',20),('super','SuperReward',40)]:
   group=3798101+offset+i;new_reward(group,d[col],track,i);d[col]=str(group)
  if '备注' in d:d['备注']=f'星璃通行证Lv{i+1}；免费/高级/至尊独立轨'
  levels.add(d)
 score=tab('ActvScore__ActvScoreTask');score.clone('2217','3791',TaskDesc=SCORE_DESC[0],Score=1,TaskType=440,Parameter1=3791001)
 for old,new in [('130114','3791201'),('130115','3791202')]:tab('Pack__Pack').clone(old,new,Tag='')
 tasks=tab('ActvTask__ActvTask')
 for i,(points,q) in enumerate(zip(p['cum_points'],p['cum_coins'])):
  g=3799101+i;rw.add({'ID':str(seq),'RewardID':str(g),'ItemType':'1','ItemID':'3791001','MinNum':str(q),'DropType':'1','DropPara':'10000','DisplayOrder':'1'});seq+=1
  tasks.clone('850531',str(37930101+i),ContentID='3793',TaskType='902',Count=str(points),Parameter1='3793',Reward=str(g),Order=str(len(p['cum_points'])-i))
 whitelist=[str(x) for x in range(3791101,3791107)]+['3791201','3791202','211241','211242','211246','211248']+[str(x) for x in range(800060,800065)]
 assert len(whitelist)==17 and len(set(whitelist))==17
  ao=tab('ActvOnline__ActvOnline');ao.clone('102267','103794',ActvName=TITLES_BP[0],ActvDesc=BP_DESC[0],ContentID='3792',PlayerLv='6,99',ActvRule='379210',TopResource='3791001',ItemRecycle='3791001,2100',Priority='984',ForbidRestartOpen='1')
  ao.clone('101048','103795',ActvName=TITLES_CUM[0],ActvDesc=CUM_DESC[0],ContentID='3793',PlayerLv='6,99',ActvRule='379211',TopResource='3791001',ItemRecycle='3791001,2100',Priority='983',RechargePointPackWhitelist='|'.join(whitelist),ForbidRestartOpen='1')
  ao.update('103792',ItemRecycle='3791002,82062012')
 for aid in ['103794','103795']:ao.update(aid,ActvIcon=ao.get('103791')['ActvIcon'],ActvImg=ao.get('103791')['ActvImg'])
 # New cash packs also join the existing black-Friday global cumulative lists,
 # preserving every existing SKU and each instance's actual deployment window.
 for aid in ['100652','100653','100654','100655','100656']:
  old=ao.get(aid)['RechargePointPackWhitelist'].split('|');ao.update(aid,RechargePointPackWhitelist='|'.join(dict.fromkeys(old+['3791201','3791202'])))
 obtains=tab('ItemObtain__ItemObtain');obtains.clone('965207','965209',ObtainName=TITLES_BP[0],Value='103794');obtains.clone('965207','965210',ObtainName=TITLES_CUM[0],Value='103795')
 item=tab('Item__Item');item.update('3791001',ObtainID='965207|965209|965210')
 rules=tab('RuleTips__RuleTips');rules.clone('1017','379210');rules.clone('40022','379211',Title=TITLES_CUM[0],Content=CUM_DESC[0])
 # Remove the old rule's diamond-buy-level clause; BuyLv=0 only hides that UI.
 # Server flag enforcement is an explicit separate ed dependency, never claimed
 # as implemented by configuration. The old UpgradePrice stays as fallback.
 old_rule=rules.get('379210')['Content'];parts=re.split(re.escape(chr(92))+'+n',old_rule);assert len(parts)==4,repr(old_rule)
  new_rule=(chr(92)+'n').join(parts[:2]+[re.sub(r'^4','3',parts[3])]);rules.update('379210',Content=new_rule)
 if key=='A':
  for pid in ['3791101','3791102','3791103','3791104','3791105','211241','211242','211246','211248']:
   group=tab('Pack__Pack').get(pid)['Content']
   rs=[dict(zip(rw.h,r)) for r in rw.rows[6:] if r and r[1]==group];coin=next(r for r in rs if r.get('ItemID')=='3791001');diamond=next(r for r in rs if r.get('ItemID')=='1002');old=int(coin['MinNum']);new=old*4//5;assert old*4%5==0
   rw.update(coin['ID'],MinNum=str(new));rw.update(diamond['ID'],MinNum=str(int(diamond['MinNum'])+(old-new)*100))
 else:
  for tid,g in [('37910107',3800),('37910108',4500),('37910109',5300)]:tasks.update(tid,Count=g)
  tab('Rank__RankCfg').update('103791',RankCondition='3800')
  ao.update('103791',ActvDesc=ao.get('103791')['ActvDesc'].replace('2500/4000','3800/5300'))
 # Build/clone configuration-owned locale aliases; never touch Text_ UI keys.
 text_path=W/'gdconfig/tsv/i18n/Text__Text.tsv';text=Records(text_path.read_bytes());lookup={}
 for i,row in enumerate(text.rows):
  if row and row[0].startswith(('TXT_','Text_','LC_')):
   for k in row[0].split('|'):lookup.setdefault(k,[]).append((i,row))
 new_text={}
 def put(k,translations):
  assert k not in lookup and len(translations)==16 and all(translations),k
  row=[k,'AI','']+translations;new_text[k]=dict(zip(LANGS,translations));text.append(row)
 def clone_text(old,new):
  row=lookup[old][-1][1];put(new,row[3:19])
 for prefix,vals in [('TXT_ActvOnline_ActvName_103794',TITLES_BP),('TXT_ActvOnline_ActvDesc_103794',BP_DESC),('TXT_ActvOnline_ActvName_103795',TITLES_CUM),('TXT_ActvOnline_ActvDesc_103795',CUM_DESC),('TXT_ActvScoreTask_TaskDesc_3791',SCORE_DESC),('TXT_RuleTips_Title_379211',TITLES_CUM),('TXT_RuleTips_Content_379211',CUM_DESC),('TXT_ItemObtain_ObtainName_965209',TITLES_BP),('TXT_ItemObtain_ObtainName_965210',TITLES_CUM)]:put(prefix,vals)
 for old,new in [('TXT_Pack_Name_130114','TXT_Pack_Name_3791201'),('TXT_Pack_Name_130115','TXT_Pack_Name_3791202'),('TXT_RuleTips_Title_1017','TXT_RuleTips_Title_379210'),('TXT_ItemObtain_ObtainDesc_965207','TXT_ItemObtain_ObtainDesc_965209'),('TXT_ItemObtain_ObtainDesc_965207','TXT_ItemObtain_ObtainDesc_965210')]:clone_text(old,new)
 original=lookup['TXT_RuleTips_Content_1017'][-1][1][3:19];translations=[]
 for value in original:
   arr=re.split(re.escape(chr(92))+'+n',value);assert len(arr)==4,value[:120];translations.append((chr(92)+'n').join(arr[:2]+[re.sub(r'^4','3',arr[3])]))
 put('TXT_RuleTips_Content_379210',translations)
 if key=='B':
  k='TXT_ActvOnline_ActvDesc_103791';i,row=lookup[k][-1];aliases=row[0].split('|');assert aliases==[k],aliases
  rr=row.copy()
  for col in range(3,19):rr[col]=rr[col].replace('2500','3800').replace('4000','5300').replace('2,500','3,800').replace('4,000','5,300')
  text.change(i,rr)
 payload={}
 for name,t in tabs.items():
  path=W/'gdconfig/tsv'/f'{name}.tsv';path.write_bytes(t.bytes());payload['gdconfig/tsv/'+name+'.tsv']=hashlib.sha256(t.bytes()).hexdigest()
 text_path.write_bytes(text.bytes());payload['gdconfig/tsv/i18n/Text__Text.tsv']=hashlib.sha256(text.bytes()).hexdigest()
 receipt={'plan':key,'base':BASE,'wt':str(W),'branch':git('branch','--show-current').decode().strip(),'parameters':p,'bp_coin_rows':BP,'bp_level_cost':LEVEL_COST,'bp_level_ids':[379201+i for i in range(20)],'ids_checked_refs':refshas,'id_collision_checks':collision,'reward_groups_new':sorted(reward_groups),'reward_seq_start':initial_seq,'reward_seq_end':seq-1,'whitelist':whitelist,'generic_whitelist_assumption':'800060..64 = W3 AO103017 -> ActvPack3013; waiting leader confirmation; excludes shovel13701..05','new_text':new_text,'before_hash':before,'paths':payload,'pushed':False,'approved':False,'deployment':'none; two independent iGame ticket TODOs','code_dependency':'server BuyLv guard plus successful-draw-only BP progress/recycle/refund tests are not implemented by this TSV draft'}
 (out/'配置草案.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'plan':key,'files':len(payload),'new_text':len(new_text),'reward_seq':[initial_seq,seq-1],'AO':[103794,103795],'bp_content':3792,'level_group':3792,'task':3791,'whitelist':len(whitelist)},ensure_ascii=False))
if __name__=='__main__':main()
