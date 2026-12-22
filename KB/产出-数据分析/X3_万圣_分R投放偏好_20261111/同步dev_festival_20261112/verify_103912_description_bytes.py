"""反读16语种真实bytes，确认仅删指定原句且描述均非空，不触发回退/裸key。"""
from pathlib import Path
import csv,hashlib,json,subprocess,sys

ROOT=Path(r'D:\x3p-wt-daily-recharge-df-20261112')
HERE=Path(__file__).resolve().parent
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else Path(r'D:\X3Export\daily-recharge-df-20261112-desc-r2/official_export')
KEY='TXT_ActvOnline_ActvDesc_103912'
BASE='062bd533aae450671e2f06e6dff068ac48ac6d02'
records=json.loads((HERE/'103912_16语种删句对照.json').read_text(encoding='utf-8'))
sys.path.insert(0,str(OUT/'python_pb'))
import CustomMessage_pb2,ActvOnline_pb2
verified=[]
for record in records:
    language=record['language'];text=record['after']
    message=CustomMessage_pb2.CDictStringStringInnerMessage()
    message.ParseFromString((OUT/'ProtoGen/i18n'/(language+'.bytes')).read_bytes())
    assert message.Vals[KEY]==text and text and '1500' not in text and '500' not in text
    assert record['before'].count(record['removed'])==1
    assert record['before'].replace(record['removed'],'',1)==text
    verified.append(language)
ao=ActvOnline_pb2.CActvOnline();ao.ParseFromString((OUT/'ProtoGen/ActvOnline.bytes').read_bytes())
partial=(OUT.parent/'CfgProtoTextEx.cs').read_text(encoding='utf-8')
assert 'TXT_ActvOnline_ActvDesc_{ID}' in partial
assert 103912 in ao.Configs  # ActvDesc是按ID生成的C#本地化属性，不是protobuf字段。
changes=subprocess.check_output(['git','-C',str(ROOT),'diff','--name-only',BASE,'6a611b14776dfeb40c53c9e71fe550a4ccebf93f','--']).decode().splitlines()
assert set(changes)=={'gdconfig/tsv/ActvOnline__ActvOnline.tsv','gdconfig/tsv/i18n/Text__Text.tsv'},changes
# 确认源配置和实发奖励均未因删句而变；实际奖励仍由Reward67130控制。
assert ao.Configs[103912].ContentID==3908
assert not ao.Configs[103912].ItemRecycle
assert all(not set(ao.Configs[i].RechargePointPackWhitelist).intersection(range(5050101,5050107)) for i in [100652,100653,100654,100655,100656,103911,103912])
result={'passed':True,'key':KEY,'languages_read_back':verified,'language_count':len(verified),'all_nonempty':True,'only_existing_sentence_deleted':True,'raw_localized_key_unchanged':True,'item_recycle_103912_unchanged_empty':True,'group_buy_5050101_5050106_not_added':True,'changed_files_since_062bd':changes,'new_player_text_created':False,'ui_path':'UIActvTaskTemplate.RefreshView -> UIHelper.SetActivityBaseInfo -> desc.text = cfg.ActvDesc','empty_description_branch_not_needed':'原有钥匙句和日刷新句均保留；16语种bytes均非空，无需清空整条','runtime_tested':False}
report_name=sys.argv[2] if len(sys.argv)>2 else '103912_16语种bytes与范围验证.json'
(HERE/report_name).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
