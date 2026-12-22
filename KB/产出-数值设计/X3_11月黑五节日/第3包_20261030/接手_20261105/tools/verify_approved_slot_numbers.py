"""Read back the approved combined TSVs and optionally their exported bytes."""
from pathlib import Path
import csv,io,json,subprocess,hashlib,argparse,sys,importlib
from collections import Counter,defaultdict
R=Path(__file__).resolve().parents[1];D=R/'累计奖励_对齐福箱_去双倍券_20261106'/'定稿配置合一';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
BASE='eec0f714928774489f89e3e657cf1ba97eda56e3'
def read(raw):
 rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));return {r[0]:dict(zip(rows[5],r)) for r in rows[6:] if r and r[0]}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--bytes',action='store_true');args=ap.parse_args();checks=[];cache={}
 def t(name):
  if name not in cache:cache[name]=read((W/'gdconfig/tsv'/f'{name}.tsv').read_bytes())
  return cache[name]
 def ok(name,condition,detail=None):
  assert condition,(name,detail);checks.append({'check':name,'pass':True,'detail':detail})
 rw=t('Reward__Reward');groups=defaultdict(list)
 for r in rw.values():groups[r['RewardID']].append(r)
 def inv(g):
  c=Counter()
  for r in groups[str(g)]:c[r['ItemID']]+=int(r['MinNum'])
  return c
 bp=t('ActvBattlePassScore__BattlePassScore')['3792'];lv=sorted([r for r in t('ActvBattlePassScore__BattlePassScoreReward').values() if r['Group']=='3792'],key=lambda r:int(r['Level']))
 ok('BP20 levels, first1 then19x100',len(lv)==20 and [int(r['Count']) for r in lv]==[1]+[100]*19)
 ok('BP direct mode and no buy-level UI',bp['ScoreMode']=='1' and bp['BuyLv']=='0' and bp['TaskID']=='3791' and bp['Pack']=='3791201|3791202')
 tracks={col:sum((inv(r[col]) for r in lv),Counter()) for col in ['FreeReward','AdvanceReward','SuperReward']}
 ok('BP coin10/44/160', [tracks[c]['3791001'] for c in tracks]==[10,44,160],{c:dict(v) for c,v in tracks.items()})
 cum=sorted([r for r in t('ActvTask__ActvTask').values() if r['ContentID']=='3793'],key=lambda r:int(r['Count']))
 ok('recharge10 tiers', [int(r['Count']) for r in cum]==[50,150,500,1000,2000,5000,7000,10000,15000,20000])
 ok('recharge2295 coins', [inv(r['Reward'])['3791001'] for r in cum]==[5,10,25,40,75,240,300,400,600,600])
 ok('recharge key902',all(r['TaskType']=='902' and r['Parameter1']=='3793' for r in cum))
 phase=sorted([r for r in t('ActvTask__ActvTask').values() if r['ContentID']=='103791'],key=lambda r:int(r['Count']))
 ok('nine phase gates', [int(r['Count']) for r in phase]==[25,125,250,500,1000,2000,3000,4000,5000])
 totals=sum((inv(r['Reward']) for r in phase),Counter());ok('phase6150medals150boxes2skins',totals==Counter({'3791002':6150,'3791005':150,'5304403':1,'5304405':1}),dict(totals))
 ok('skin gates',inv(phase[6]['Reward'])==Counter({'5304403':1}) and inv(phase[8]['Reward'])==Counter({'5304405':1}))
 base=read(subprocess.check_output(['git','-C',str(W),'show',BASE+':gdconfig/tsv/Reward__Reward.tsv']))
 packs=t('Pack__Pack');prices=t('Pack__PackPrice')
 main_groups={packs[str(p)]['Content'] for p in range(3791100,3791107)}
 ok('main entire rewards unchanged',{k:r for k,r in rw.items() if r['RewardID'] in main_groups}=={k:r for k,r in base.items() if r['RewardID'] in main_groups})
 ok('flash20percent', [inv(packs[str(p)]['Content'])['3791001'] for p in [211241,211242,211246,211248]]==[30,120,600,600])
 ok('BP dollars999/1999', [int(prices[packs[str(p)]['Price']]['Dollar']) for p in [3791201,3791202]]==[999,1999])
 ao=t('ActvOnline__ActvOnline');ok('new AO type/content',ao['103794']['ActvType']=='22' and ao['103794']['ContentID']=='3792' and ao['103795']['ActvType']=='5' and ao['103795']['ContentID']=='3793')
 whitelist=[str(x) for x in range(3791101,3791107)]+['3791201','3791202','211241','211242','211246','211248']+[str(x) for x in range(800060,800065)]
 ok('dedicated whitelist17',ao['103795']['RechargePointPackWhitelist'].split('|')==whitelist)
 baseao=read(subprocess.check_output(['git','-C',str(W),'show',BASE+':gdconfig/tsv/ActvOnline__ActvOnline.tsv']))
 for aid in ['100652','100653','100654','100655','100656']:
  before=baseao[aid]['RechargePointPackWhitelist'];expected=before+'|3791201|3791202' if aid=='100652' else before
  ok('global whitelist scope '+aid,ao[aid]['RechargePointPackWhitelist']==expected)
 for aid,value in {'103792':'3791002,82062012','103794':'3791001,2100','103795':'3791001,2100'}.items():ok('own mail recovery '+aid,ao[aid]['ItemRecycle']==value and ao[aid]['CloseType']=='1')
 ok('no coupon reward source',not any(r['ItemID']=='3791004' for r in rw.values()))
 ok('coupon whitelist disabled',t('ActvGiftCoupon__ActvGiftCoupon')['3791']['PackIDs']=='')
 ok('rank qualification2500',t('Rank__RankCfg')['103791']['RankCondition']=='2500')
 ok('six symbols',t('ActvSlotMachine__ActvSlotMachine')['103791']['SymbolItems']=='3791003,55015,3791005,3791002,52003,3791001')
 receipt=json.loads((D/'重放回执.json').read_text(encoding='utf-8'))
 for rel,x in receipt['paths'].items():ok('applied source '+Path(rel).name,hashlib.sha256((W/rel).read_bytes()).hexdigest()==x['after'])
 paths=subprocess.check_output(['git','-C',str(W),'diff','--name-only',BASE]).decode().splitlines();ok('TSVs only',all(p.startswith('gdconfig/tsv/') and p.endswith('.tsv') for p in paths),paths)
 actual={}
 if args.bytes:
  export=json.loads((D/'导表回执.json').read_text(encoding='utf-8'));ok('official export0',export['exit_code']==0)
  sys.path.insert(0,str(W/'gdconfig/temp_dev/python_pb'))
  for name in ['Reward','ActvTask','ActvOnline','BattlePassScore','BattlePassScoreReward','ActvGiftCoupon']:
   module=importlib.import_module(name+'_pb2');model=getattr(module,'C'+name)();model.ParseFromString((W/'gdconfig/temp_dev/ProtoGen'/f'{name}.bytes').read_bytes());actual[name]=model
  ok('bytes BP first1',actual['BattlePassScoreReward'].Configs[379201].Count==1)
  ok('bytes phase3000/5000',actual['ActvTask'].Configs[37910107].Count==3000 and actual['ActvTask'].Configs[37910109].Count==5000)
  ok('bytes coupon disabled',len(actual['ActvGiftCoupon'].Configs[3791].PackIDs)==0)
  for aid in [103794,103795]:ok('bytes recovery '+str(aid),list(actual['ActvOnline'].Configs[aid].ItemRecycle)==[3791001,2100])
  ar=actual['Reward'];sums=Counter()
  for r in ar.Configs.values():
   if r.RewardID in range(3799101,3799111):
    assert len(r.NumList)==1
    sums[r.ItemID]+=r.NumList[0]
  ok('bytes cum2295',sums[3791001]==2295)
 out={'checks':checks,'checks_passed':len(checks),'paths':paths,'bp_tracks':{c:dict(v) for c,v in tracks.items()},'phase_inventory':dict(totals),'same_window_required':'Nov30-Dec6; same SID/end second; independent child closure forbidden','runtime_verified':False,'remaining':'BuyLv server flag, successful-spin task event, actual payment/award/recycle and UI/resources pending owner runtime acceptance'}
 (D/('实际bytes与数值核对.json' if args.bytes else '源配置与数值核对.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('PASS',len(checks),'checks; bytes',args.bytes,'files',len(paths))
if __name__=='__main__':main()
