import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]))
from mr_ops import request
result=[]
for iid in (5944,5941):
    m=request('GET',f'/projects/2859/merge_requests/{iid}')
    if m['state']=='opened':
        title=m['title'] if m['title'].startswith('Draft:') else 'Draft: '+m['title']
        note='\n\n## 暂停：用户要求先核入口与原界面\n\n2026-11-20 leader新派单：保持Draft，不再推送；只读核实“从海域藏品进入、走原界面”的入口链及与51ee824242c分流修复关系。当前17行绑定保留待用户决定，不自行合入或继续开发。\n'
        m=request('PUT',f'/projects/2859/merge_requests/{iid}',{'title':title,'description':m['description']+note})
    result.append({'iid':iid,'state':m['state'],'draft':m.get('draft',m.get('work_in_progress')),'sha':m['sha']})
p=Path(__file__).parents[1]/'入口原界面_只读核查_20261120'
p.mkdir(exist_ok=True)
(p/'MR暂停回执.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
