from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
OUT=Path(r'D:\X3Export\daily-task-name-df-20261112-r6-merge')
info=json.loads((HERE/'变更说明.json').read_text(encoding='utf-8'))
sys.path.insert(0,str(OUT/'official_export/python_pb'))
import CustomMessage_pb2,ActvKvkTask_pb2,ActvOnline_pb2,Reward_pb2,Item_pb2
for lang,prefix in info['languages'].items():
 msg=CustomMessage_pb2.CDictStringStringInnerMessage()
 msg.ParseFromString((OUT/'official_export/ProtoGen/i18n'/(lang+'.bytes')).read_bytes())
 assert all(msg.Vals[k]==prefix for k in info['keys']),lang
 assert msg.Vals['TXT_ActvOnline_ActvDesc_103912'].strip(),lang
def load(module,cls,name):
 m=getattr(module,cls)();m.ParseFromString((OUT/'official_export/ProtoGen'/(name+'.bytes')).read_bytes());return m
task=load(ActvKvkTask_pb2,'CActvKvkTask','ActvKvkTask')
ao=load(ActvOnline_pb2,'CActvOnline','ActvOnline')
reward=load(Reward_pb2,'CReward','Reward');item=load(Item_pb2,'CItem','Item')
assert 'TaskNameFormat' not in ActvKvkTask_pb2.CActvKvkTaskCfg.DESCRIPTOR.fields_by_name
assert {k:(v.TaskType,v.Count,v.Parameter1,v.Reward) for k,v in task.Configs.items() if k in [119,121,122,123]}=={
119:(901,1,105,67121),121:(902,500,3908,67130),122:(901,1,105,15720004),123:(902,200,3912,67131)}
assert ao.Configs[103911].ContentID==3912 and ao.Configs[103912].ContentID==3908
assert reward.Configs[16120300].ItemID==1243 and list(reward.Configs[16120300].NumList)==[1500]
assert reward.Configs[16120301].ItemID==180200 and list(reward.Configs[16120301].NumList)==[1]
assert len(reward.RewardInfos[67132].IDs)==81
assert item.Configs[180200].DKIcon=='DK_icon_memorial_card_choice_chest'
assert all(not set(ao.Configs[i].RechargePointPackWhitelist).intersection(range(5050101,5050107)) for i in [103911,103912])
assert not ao.Configs[103912].ItemRecycle
partial=(OUT/'CfgProtoTextEx.cs').read_text(encoding='utf-8-sig')
assert 'TXT_ActvKvkTask_TaskNameFormat_{ID}' in partial and 'public string TaskNameFormat' in partial
result={'passed':True,'languages':16,'four_task_formats_verified':True,'no_server_protocol_field_added':True,
 'counts_and_rewards_preserved':True,'choice_cards':81,'icon':'DK_icon_memorial_card_choice_chest',
 'recycle_empty_preserved':True,'group_buy_not_added_to_daily':True,'runtime_tested':False}
(HERE/'导表反读_R6合并后.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
