import json
from datetime import datetime
from pathlib import Path
R=Path(__file__).parent;S=R/'补充验收_1524'
p=S/'gui-evidence.json';m=json.loads(p.read_text(encoding='utf-8'));m.pop('superseded_by',None);m.update(recording_required=True,runtime_status='leader16:18恢复补录，等待B本轮新还原回执；当前尚未claim/Play/改偏好',queue_authority='leader16:18: B -> 01a1f6bb -> leader');p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
state={'at':datetime.now().isoformat(),'instruction':'leader16:18','order':['01a1f1a8-9113-7120-acd3-c9bf2246cb81','01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498','leader'],'scope':['大奖UISkinPreview','互赠','同一期切换提示是否重复'],'offline_audit_complete':True,'mr_notes':[903936,903938],'runtime_claimed':False,'handoff_requirement':'B reports this round Unity 已还原交回 after16:21; shared owner=leader, live_written=false, recording=false','runtime_root':'D:/SeaSupplementRuntime_20261120_1630'}
(S/'排队状态_1618.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
header='> **16:18最新排队：B还原后，本窗补录三项，再交leader。** 离线结论已写两MR（note903936/903938）；实际大奖预览、互赠、同一期重复提示补录待B本轮“Unity 已还原交回”和共享归属释放后执行。尚未claim/Play/改偏好；不能用14:32旧回执接管。[续作入口]('+str(S/'续作入口.md')+')。\n\n'
for p in [R/'README.md',R/'FINAL_接管说明.md',Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498.md')]:p.write_text(header+p.read_text(encoding='utf-8'),encoding='utf-8')
print('queue reactivated; no shared-Unity calls or writes')
