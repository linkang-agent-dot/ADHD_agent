import json,sys
from pathlib import Path
ROOT=Path(__file__).parent
sys.path.insert(0,str(ROOT.parent))
from mr_ops import request
note='''## 用户最新确认：海域藏品内主动选黑五也走原界面

用户看录屏后追问“为啥不走原界面呢”，并明确确认：海域藏品里主动选黑五，也应继续用原主书架和原UICardBook详情。本MR现有两文件仅解决默认入口，仍保留主动切节日分流，不能算完整满足该预期。已恢复Draft，待补齐海域藏品上下文的整条原界面链后重验、重录。此前50秒录像保留为旧范围测试记录，不作为新完整要求验收通过。

原共享Unity已按本轮原像全部还原并交回leader，原MVID93900a16、HEAD/index/status/文件/偏好恢复；未合并任何MR。

---
'''
out=[]
for iid in (5953,5954):
    m=request('GET',f'/projects/2859/merge_requests/{iid}');assert m['state']=='opened'
    desc=m['description'] if m['description'].startswith('## 用户最新确认：海域藏品内主动选黑五也走原界面') else note+m['description']
    title=m['title'] if m['title'].startswith('Draft: ') else 'Draft: '+m['title']
    m=request('PUT',f'/projects/2859/merge_requests/{iid}',{'title':title,'description':desc})
    out.append({'iid':iid,'draft':m['draft'],'sha':m['sha'],'state':m['state']})
(ROOT/'用户确认黑五也走原界面_暂停回执.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False))
