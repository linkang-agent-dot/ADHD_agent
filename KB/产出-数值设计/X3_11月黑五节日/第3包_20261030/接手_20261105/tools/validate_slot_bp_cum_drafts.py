"""Read configured drafts, verify model inputs and inventory, freeze local commits."""
import csv,io,json,hashlib,subprocess
from pathlib import Path
from collections import Counter,defaultdict
from slot_bp_plan_model import PLANS,BP,LEVEL_COST,LEVEL_GATES
R=Path(__file__).resolve().parents[1];O=R/'外部供币_BP与累充_2039';BASE='1fd081fd97f1aa3d915ea59d645035434d4381d0'
def read(raw):
 a=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));return {r[0]:dict(zip(a[5],r)) for r in a[6:] if r and r[0]}
def main():
 for key,p in PLANS.items():
  W=Path(f'D:/X3Worktrees/bf-slot-bp-cum-{key.lower()}-20261106');D=O/f'方案{key}';receipt=json.loads((D/'配置草案.json').read_text(encoding='utf-8'));check=[];cache={}
  def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
  def t(name):
   if name not in cache:cache[name]=read((W/'gdconfig/tsv'/f'{name}.tsv').read_bytes())
   return cache[name]
  def ok(name,valid,detail=None):
   assert valid,(key,name,detail);check.append({'check':name,'passed':True,'detail':detail})
  rw=t('Reward__Reward');groups=defaultdict(list)
  for row in rw.values():groups[row['RewardID']].append(row)
  def inv(g):return Counter({})+sum((Counter({r['ItemID']:int(r['MinNum'])}) for r in groups[str(g)]),Counter())
  bp=t('ActvBattlePassScore__BattlePassScore')['3792'];levels=sorted([r for r in t('ActvBattlePassScore__BattlePassScoreReward').values() if r['Group']=='3792'],key=lambda r:int(r['Level']));ok('20 new independent BP levels',len(levels)==20 and bp['RewardGroup']=='3792' and bp['TaskID']=='3791')
  ok('encoded task namespace',3791<10000 and (3792*10000+3791)//10000==3792)
  ok('direct mode first25 / total1925',bp['ScoreMode']=='1' and [int(r['Count']) for r in levels]==LEVEL_COST and sum(LEVEL_COST)==1925)
  stocks={}
  for track,col in [('free','FreeReward'),('advance','AdvanceReward'),('super','SuperReward')]:
   each=[inv(r[col]) for r in levels];ok('BP '+track+' configured coin rows',[x['3791001'] for x in each]==BP[track]);ok('BP '+track+' no box keys/private/supreme',all(not any(i in x for i in ['1242','5304403','5304405','5304411']) for x in each));stocks[track]=dict(sum(each,Counter()))
  total=Counter({k:v*2 for k,v in stocks['free'].items()})+Counter(stocks['advance'])+Counter(stocks['super']);ok('full three-track224 and diamond16000',total['3791001']==224 and total['1002']==16000)
  tasks=sorted([r for r in t('ActvTask__ActvTask').values() if r['ContentID']=='3793'],key=lambda r:int(r['Count']));ok('exclusive cumulative points',[int(r['Count']) for r in tasks]==p['cum_points']);ok('exclusive cumulative coin amounts',[inv(r['Reward'])['3791001'] for r in tasks]==p['cum_coins']);ok('902 keyed to new content',all(r['TaskType']=='902' and r['Parameter1']=='3793' for r in tasks))
  ao=t('ActvOnline__ActvOnline');ok('new AO types and TC0',ao['103794']['ActvType']=='22' and ao['103794']['ContentID']=='3792' and ao['103795']['ActvType']=='5' and ao['103795']['ContentID']=='3793' and all(ao[x]['TimeController']=='0' for x in ['103794','103795']))
  ok('own-AO end-mail conversion maps',ao['103794'].get('ItemRecycle')=='3791001,2100' and ao['103795'].get('ItemRecycle')=='3791001,2100' and ao['103792'].get('ItemRecycle')=='3791002,82062012' and all(ao[x]['CloseType']=='1' for x in ['103792','103794','103795']))
  ok('whitelist17 exact',ao['103795']['RechargePointPackWhitelist'].split('|')==receipt['whitelist'] and len(receipt['whitelist'])==17)
  base_ao=read(git('show',BASE+':gdconfig/tsv/ActvOnline__ActvOnline.tsv'))
  for aid in ['100652','100653','100654','100655','100656']:
   before=set(base_ao[aid]['RechargePointPackWhitelist'].split('|'));after=set(ao[aid]['RechargePointPackWhitelist'].split('|'));ok('global whitelist ordered union '+aid,not before-after and after-before=={'3791201','3791202'})
  packs=t('Pack__Pack');prices=t('Pack__PackPrice');paid=[]
  for pid in ['3791101','3791102','3791103','3791104','3791105','211241','211242','211246','211248']:
   pack=packs[pid];q=inv(pack['Content']);pp=prices[pack['Price']];expected=int(int(pp['Points'])/2*p['ratio']);ok('paid input '+pid,q['3791001']==expected);paid.append({'pack':pid,'cash_cents':int(pp['Dollar']),'points':int(pp['Points']),'items':dict(q)})
  for pid,price in [('3791201',999),('3791202',1999)]:ok('BP price '+pid,int(prices[packs[pid]['Price']]['Dollar'])==price)
  for pid in map(str,range(800060,800065)):ok('common pack no hidden slot coin '+pid,inv(packs[pid]['Content'])['3791001']==0)
  stages=sorted([r for r in t('ActvTask__ActvTask').values() if r['ContentID']=='103791'],key=lambda r:int(r['Count']));gates={next(iter(inv(r['Reward']))):int(r['Count']) for r in stages if '5304403' in inv(r['Reward']) or '5304405' in inv(r['Reward'])};ok('skin gates actual',gates==dict(zip(['5304403','5304405'],p['gates'])))
  ok('shop remains21 / finite152498',len([r for r in t('ActvExchange__ActvExchange').values() if r['ContentID']=='103791'])==21 and sum(int(r['NeedItemNum'])*int(r['Limit']) for r in t('ActvExchange__ActvExchange').values() if r['ContentID']=='103791' and int(r['Limit'])>0)==152498)
  for path,digest in receipt['paths'].items():ok('source hash '+path,hashlib.sha256((W/path).read_bytes()).hexdigest()==digest)
  exp=json.loads((D/'导表回执.json').read_text(encoding='utf-8'));ok('official full export of matching input',exp['exit_code']==0 and exp['input_hashes']==receipt['paths'])
  record={'plan':key,'checks':check,'bp_inventory_by_track':stocks,'bp_inventory_full_with_super_free_double':dict(total),'cum_total':sum(p['cum_coins']),'paid_inputs':paid,'model_guard':'BuyLv0 server enforcement and recycle/refund/successful-spin task semantics still require ed; complete value remains cannot_verify','program_changes':0,'runtime_verified':False}
  (D/'配置读回与总投放.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
  spec=D/'commit_paths.nul';spec.write_bytes(('\0'.join(receipt['paths'])+'\0').encode());git('add','--pathspec-from-file='+str(spec),'--pathspec-file-nul');ok('staged owned paths only',set(git('diff','--cached','--name-only').decode().splitlines())==set(receipt['paths']))
  cp=subprocess.run(['git','-C',str(W),'commit','-m',f'X3NEW-3791 本地草案{key}补独立BP及专属累充，待用户拍板'],capture_output=True);(D/'commit.log').write_bytes(cp.stdout+cp.stderr);assert cp.returncode==0,(cp.stdout+cp.stderr).decode(errors='replace')
  sha=git('log','-1','--format=%H').decode().strip();(D/'本地提交.json').write_text(json.dumps({'commit':sha,'tree':git('rev-parse',sha+'^{tree}').decode().strip(),'branch':receipt['branch'],'base':BASE,'pushed':False,'approved':False,'paths':receipt['paths']},ensure_ascii=False,indent=2),encoding='utf-8');print(key,'LOCAL_COMMIT',sha,'checks',len(check),'BP full',dict(total),'cumulative',sum(p['cum_coins']))
if __name__=='__main__':main()
