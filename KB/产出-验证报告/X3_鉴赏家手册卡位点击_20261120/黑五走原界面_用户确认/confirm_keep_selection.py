import json,sys
from datetime import datetime
from pathlib import Path
R=Path(__file__).parent;sys.path.insert(0,str(R.parent))
from mr_ops import request
actor=request('GET','/user');body='用户确认保持：选册同步副作用保持现状——看哪本册，卡包入口和相关红点就跟哪本，与“海域走原界面”一致；不提修复 MR。剩余大奖 UISkinPreview／互赠／同一期切换提示是否重复弹／节日开包／领奖状态，照旧排 B 本轮逐字节还原后实机补录；当前未接管共享 Unity。'
out=[]
for iid,sha in [(5953,'c24fd61b3bbd3f6b9362662112458d5763386f68'),(5954,'86482982f7dbfb9934203508e90cc29006ef80c9')]:
    route=f'/projects/2859/merge_requests/{iid}';m=request('GET',route);assert m['sha']==sha
    notes=request('GET',route+'/notes?per_page=100&sort=desc');found=[n for n in notes if n['body']==body and n['author']['id']==actor['id']]
    n=found[0] if found else request('POST',route+'/notes',{'body':body});check=request('GET',route+'/notes/'+str(n['id']));assert check['body']==body
    out.append({'iid':iid,'sha':sha,'state':m['state'],'note_id':n['id'],'url':m['web_url']+'#note_'+str(n['id']),'readback_equal':True})
receipt={'at':datetime.now().isoformat(),'authority':'leader16:26 user decision: 用户确认保持','decision':'keep selection synchronization; no fix MR','body':body,'comments':out,'runtime_queue':'after B current-round exact restoration; not claimed','runtime_remaining':['grand reward UISkinPreview','mutual gifts','same-period switch prompt repetition','festival packs','reward button state']}
(R/'用户确认保持_选册同步.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
header='> **用户确认保持（16:26派送）**：看哪本册，卡包入口及相关红点就跟哪本；保持现状，不提修复MR。两入口MR已补“用户确认保持”评论。大奖预览／互赠／重复提示／节日开包／领奖状态仍排B本轮还原之后补录；当前未接管Unity。\n\n'
for p in [R/'README.md',R/'FINAL_接管说明.md',Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498.md')]:p.write_text(header+p.read_text(encoding='utf-8'),encoding='utf-8')
q=R/'补充验收_1524/排队状态_1618.json';d=json.loads(q.read_text(encoding='utf-8'));d.update(user_decision='保持选册同步，不提修复MR',decision_authority='leader16:26',remaining=receipt['runtime_remaining']);q.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False))
