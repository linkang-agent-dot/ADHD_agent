"""Reconcile delivered final40 provenance without recalculating or changing budgets."""
import json,hashlib,datetime
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'数值改版_200_400_20261030'
model=p/'全来源配置核账.json'
j=json.loads(model.read_text(encoding='utf-8'))
source=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\40铲_提交与MR回读验证.json')
receipt=json.loads(source.read_text(encoding='utf-8'))
budget=json.loads((p/'直售链预算边界.json').read_text(encoding='utf-8'))
assert j['puzzle']['requested_total']==40
assert receipt['total_shovels']==40 and receipt['remote_feature_sha']=='bd9fe0414a3a17dcceca8fa6cfa9a134769b36f7'
assert {x['puzzle_fully_claimed_shovels'] for x in budget['results']}=={0,40}
assert j['puzzle']['distribution']['cells']['total']+j['puzzle']['distribution']['lines']['total']+j['puzzle']['distribution']['full_clear']['total']==40
before=hashlib.sha256(model.read_bytes()).hexdigest()
j['puzzle']['final40_source_submission']=receipt
j['puzzle']['source_status']='SOURCE_SUBMITTED_REMOTE_VERIFIED_RUNTIME_PENDING'
j['puzzle']['change']='User-final40:25cells*1+10lines*1+full5; source bd9fe041/MR4705 submitted, target unmerged and final40 runtime unverified. No empty-reward compatibility or diamond redistribution.'
model.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
proof={'verified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'model_puzzle_total':40,'distribution':'25*1+10*1+5','source_receipt':str(source),'source_commit':receipt['remote_feature_sha'],'mr':receipt['mr']['url'],'conditional_budget_values':[0,40],'budget_recalculation_needed':False,'budget_file_unchanged':True,'model_before_sha':before,'model_after_sha':hashlib.sha256(model.read_bytes()).hexdigest(),'formal_stage_thresholds_finalized':False,'target_merged':False,'runtime40_verified':False,'unity_owner':'album'}
(p/'最终40输入交付_模型对账.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print('FINAL40_MODEL_AND_BUDGET_INPUT_CONFIRMED')
