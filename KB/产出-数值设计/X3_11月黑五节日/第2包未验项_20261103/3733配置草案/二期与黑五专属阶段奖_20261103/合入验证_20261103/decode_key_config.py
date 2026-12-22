from pathlib import Path
import sys,importlib,json,hashlib,subprocess
W=Path(r'D:/X3Worktrees/bf3733-merged-df11-20261103');O=Path(__file__).parent;P=W/'gdconfig/temp_dev'
sys.path.insert(0,str(P/'python_pb'))
def load(n):
 x=getattr(importlib.import_module(n+'_pb2'),'C'+n)();x.ParseFromString((P/'ProtoGen'/(n+'.bytes')).read_bytes());return x
ao,fs,shelves,packs,prices,rs=[load(n) for n in ['ActvOnline','ActvFlashSale','ActvFlashSalePack','Pack','PackPrice','Reward']]
def rewards(group):
 return [{'row_id':x.ID,'item_type':x.ItemType,'item_id':x.ItemID,'amount':list(x.NumList),'drop_type':x.DropType,'drop_para':x.DropParaVal} for x in rs.Configs.values() if x.RewardID==group]
phases=[]
for aid,cid in [(101049,8210),(101051,8212)]:
 a=ao.Configs[aid];c=fs.Configs[cid];assert a.ContentID==cid
 stages=[{'threshold':n,'reward_group':g,'rewards':rewards(g)} for n,g in zip(c.StageThresholds,c.StageRewardIds)]
 assert [s['threshold'] for s in stages]==[2,5,10]
 assert [[(r['item_id'],r['amount']) for r in s['rewards']] for s in stages]==[[(230012,[1])],[(230013,[1])],[(52003,[1])]]
 slots=sorted([s for s in shelves.Configs.values() if s.Group==c.PackGroup],key=lambda s:s.Sort)
 assert len(slots)==9 and c.PersonalLimitPerWindow==1
 rows=[]
 for s in slots:
  p=packs.Configs[s.PackId]
  price={'gems':p.GemPrice} if p.UseGem else {'price_id':p.Price,'usd_cents':prices.Configs[p.Price].Dollar}
  rows.append({'shelf_id':s.Id,'sort':s.Sort,'pack_id':s.PackId,'price_type':s.PriceType,'price':price,'global_limit':s.GlobalLimit,'rewards':rewards(p.Content)})
 phases.append({'ao':aid,'content':cid,'pack_group':c.PackGroup,'stages':stages,'personal_limit_per_window':c.PersonalLimitPerWindow,'schedule_offsets':c.ScheduleOffsets,'durations':c.Durations,'shelves':rows})
second=next(x for x in phases[1]['shelves'] if x['pack_id']==211241)
assert second['price']['usd_cents']==499
assert any(r['item_id']==1057 and r['amount']==[12] for r in second['rewards'])
wl={str(i):[p for p in range(211241,211249) if p in ao.Configs[i].RechargePointPackWhitelist] for i in range(100652,100657)}
assert all(len(x)==8 for x in wl.values())
status=subprocess.check_output(['git','-C',str(W),'status','--porcelain']).decode().strip();assert not status,status
d={'commit':subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD']).decode().strip(),'decoded_from':'fresh local ExportTable ProtoGen/*.bytes','phases':phases,'new_cash_whitelist':wl,'low_499_compass_12_verified':True,'third_threshold_kept':10,'all_stage_counts_1':True,'clean_after_export':True,'runtime_tested':False}
(O/'key_config_decoded.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'commit':d['commit'],'phases':[{'ao':x['ao'],'content':x['content'],'thresholds':[s['threshold'] for s in x['stages']],'items':[s['rewards'][0]['item_id'] for s in x['stages']],'counts':[s['rewards'][0]['amount'] for s in x['stages']],'shelf_count':len(x['shelves'])} for x in phases],'low_499_compass_12_verified':True,'cash_whitelist_five_ao':True,'clean_after_export':True},ensure_ascii=False,indent=2))
