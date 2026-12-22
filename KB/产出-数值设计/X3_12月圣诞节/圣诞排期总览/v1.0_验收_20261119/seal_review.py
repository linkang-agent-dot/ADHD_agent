"""Persist the completed human/agent visual review against current source hashes."""
import hashlib
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
path=OUT/'gui-evidence.json'
m=json.loads(path.read_text(encoding='utf-8'))
v=json.loads((OUT/'validation.json').read_text(encoding='utf-8'))
assert v['passed']
m['targets']={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'gen_christmas_schedule.py',ROOT/'圣诞排期总览_20261119.html')}
assert list(m['targets'].values())==[v['source_sha256'],v['html_sha256']]
m['build']={'status':'not_applicable','reason':'Static schedule data generator; Python generation and AST/browser verification passed, no compiled app code.'}
shots=['final_top.png','final_rotation.png','final_owners.png']
m['runtime']=[{'view':view,'screenshot':str(OUT/shot),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':m['targets'],'reviewed':True,'notes':'Final file + isolated copy rendered; visual review passed. No custom interactions; horizontal table scrolling tested to final Jan7 column.'} for view,shot in zip(m['views'],shots)]
path.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
memory=Path(r'C:\ADHD_agent\CodexMemory\MEMORY.md')
text=memory.read_text(encoding='utf-8')
old='第1～3件完成，下一件圣诞v1.0（最新目录说明：异族顶P2和P4，P4换配置包装跟第3包；W4贬值转盘默认01-01起7天但日期待定）；不能只按14:47旧派单顶P2。用户令每件结束本轮；钓鱼不提、黑金15480不重提；正式发布依据audit。圣诞v0.9此前完成。'
new='第1～4件完成；圣诞v1.0已由生成器重出并验证最终/隔离HTML，入口=../KB/产出-数值设计/X3_12月圣诞节/_目录说明.md，验收=圣诞排期总览/v1.0_验收_20261119/README.md。异族顶P2/P4，P3保留；P4二期换配置+包装/林康/第3包12-23；W4贬值转盘/张力默认2027-01-01起7天至01-07，两端及配套待定；v0.9三项保留，旧版_bak_20261119_150934。未改配置仓；钓鱼不提、黑金15480不重提；正式发布依据audit。'
assert text.count(old)==1 or text.count(new)==1
if old in text:
    memory.write_text(text.replace(old,new),encoding='utf-8')
auth=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\W2_iGame提单_证据_20261119\submission_authorization.json')
a=json.loads(auth.read_text(encoding='utf-8'))
a['completed_steps']=[1,2,3,4]
a['next_step']='Assigned work complete: 14 iGame submissions pending approval; whitelist confirmed present via existing merged MRs5801/5808; Christmas v1.0 generated and verified. Formal deployment/hot reload before Nov23 remains publisher prerequisite.'
a['turn_boundary']='Item4 Christmas v1.0 complete. Latest decisions P2/P4 replacement, phase2 config+packaging/林康/package3, W4 dates pending implemented in generator and report only. No config repo changes.'
auth.write_text(json.dumps(a,ensure_ascii=False,indent=2),encoding='utf-8')
print('Review persisted; handoff updated.')
