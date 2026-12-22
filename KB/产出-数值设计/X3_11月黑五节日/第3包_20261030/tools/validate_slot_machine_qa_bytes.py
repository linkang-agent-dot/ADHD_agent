from pathlib import Path
import sys,json,hashlib
qa=Path(r'D:\x3-slotmachine-validation-20261030\QA_ONLY');out=Path((qa/'latest_export.txt').read_text(encoding='utf-8'));sys.path.insert(0,str(out/'python_pb'))
import ActvSlotMachineDailyTask_pb2 as daily,ActvSlotMachine_pb2 as sm,ActvSlotMachineReward_pb2 as sr,ActvOnline_pb2 as ao,ActvTask_pb2 as task,RankCfg_pb2 as rank,RankRewardSlotCfg_pb2 as slot,Reward_pb2 as reward,ActvGiftCoupon_pb2 as coupon
spec=[('ActvSlotMachineDailyTask',daily.CActvSlotMachineDailyTask),('ActvSlotMachine',sm.CActvSlotMachine),('ActvSlotMachineReward',sr.CActvSlotMachineReward),('ActvOnline',ao.CActvOnline),('ActvTask',task.CActvTask),('RankCfg',rank.CRankCfg),('RankRewardSlotCfg',slot.CRankRewardSlotCfg),('Reward',reward.CReward),('ActvGiftCoupon',coupon.CActvGiftCoupon)]
data={};files={}
for name,cls in spec:
 p=out/'ProtoGen'/(name+'.bytes');obj=cls();obj.ParseFromString(p.read_bytes());data[name]=obj;files[name]={'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':p.stat().st_size}
cfg=data['ActvSlotMachine'].Configs[903791]
assert cfg.CostItem==8501001 and list(cfg.Multipliers)==[1,5,10] and list(cfg.ScoreByResult)==[1,3,5]
assert list(cfg.PreviewItems)==[5304411,5304405,82046,82047,82048]
assert cfg.DailyTaskContentID==903791 and cfg.ShowProbability and list(cfg.RuleSymbolOrder)==[4,6,1,2,3,5]
daily_rows=sorted(data['ActvSlotMachineDailyTask'].Configs.values(),key=lambda r:r.Order)
assert len(daily_rows)==6 and [r.SymbolIndex for r in daily_rows]==[4,6,2,1,3,5] and [r.Target for r in daily_rows]==[5,3,3,2,2,2]
for index,row in enumerate(daily_rows):
 assert row.RequiredTaskID==(daily_rows[index-1].ID if index else 0) and row.RewardID in data['Reward'].RewardInfos
results=list(data['ActvSlotMachineReward'].Configs.values());assert len(results)==216 and sum(row.Weight for row in results)==1000000
assert len({tuple(row.Symbols) for row in results})==216
assert all(row.Group==903791 and row.RewardID in data['Reward'].RewardInfos for row in results)
actv=data['ActvOnline'].Configs[903791];assert actv.ActvType==504 and actv.ContentID==903791 and list(actv.RankID)==[903791]
stages=[v for v in data['ActvTask'].Configs.values() if v.ContentID==903791];assert len(stages)==9
assert sorted(v.Count for v in stages)==[20,50,85,125,170,220,280,350,430]
assert all(v.TaskType==440 and v.Parameter1==8501001 for v in stages)
assert data['RankCfg'].Configs[903791].RankType==6
assert len([v for v in data['RankRewardSlotCfg'].Configs.values() if v.RankType==903791])==11
summary={'status':'PASS','qa_only':True,'production_mapping':False,'export':str(out),'results':len(results),'weight_total':sum(v.Weight for v in results),'daily_tasks':len(daily_rows),'stages':len(stages),'rank_slots':11,'preview_items':list(cfg.PreviewItems),'files':files}
(qa/'binary_validation.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in summary.items() if k!='files'},ensure_ascii=True))

