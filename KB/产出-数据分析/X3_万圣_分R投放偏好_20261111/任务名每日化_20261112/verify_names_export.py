"""反读真实导出bytes：仅四条每日任务新增名称格式，不动服务器计数与奖励。"""
from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
OUT=Path(r'D:\X3Export\daily-task-name-df-20261112-r5')
PREVIOUS=Path(r'D:\X3Export\daily-recharge-df-20261112-desc-r3-merge')
info=json.loads((HERE/'变更说明.json').read_text(encoding='utf-8'))
sys.path.insert(0,str(OUT/'official_export/python_pb'))
import CustomMessage_pb2
for name in ['ActvKvkTask','ActvOnline','ActvTask','Reward','Item']:
 a=PREVIOUS/'official_export/ProtoGen'/(name+'.bytes')
 b=OUT/'official_export/ProtoGen'/(name+'.bytes')
 assert a.read_bytes()==b.read_bytes(),name+'业务bytes不应变化'
langs=[]
for language,prefix in info['languages'].items():
 before=CustomMessage_pb2.CDictStringStringInnerMessage()
 before.ParseFromString((PREVIOUS/'official_export/ProtoGen/i18n'/(language+'.bytes')).read_bytes())
 after=CustomMessage_pb2.CDictStringStringInnerMessage()
 after.ParseFromString((OUT/'official_export/ProtoGen/i18n'/(language+'.bytes')).read_bytes())
 assert set(after.Vals)-set(before.Vals)==set(info['keys'])
 assert all(after.Vals[k]==v for k,v in before.Vals.items())
 assert all(after.Vals[k]==prefix for k in info['keys'])
 langs.append(language)
partial=(OUT/'CfgProtoTextEx.cs').read_text(encoding='utf-8-sig')
assert 'TXT_ActvKvkTask_TaskNameFormat_{ID}' in partial
assert 'public string TaskNameFormat' in partial
result={'passed':True,'languages':langs,'keys':info['keys'],'all_previous_i18n_values_retained':True,
 'business_bytes_unchanged':['ActvKvkTask','ActvOnline','ActvTask','Reward','Item'],
 'generated_getter':'CActvKvkTaskCfg.TaskNameFormat -> TXT_ActvKvkTask_TaskNameFormat_{ID}',
 'render_examples_cn':info['cn_examples'],'runtime_tested':False}
(HERE/'导表反读_R5.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
