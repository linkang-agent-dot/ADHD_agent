import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]))
from mr_ops import request
for iid in (5940,5941):
    mr=request('GET',f'/projects/2859/merge_requests/{iid}')
    title=mr['title']
    if not title.startswith('Draft:'):title='Draft: '+title
    note='\n\n## 11-20 实机发现：本版未修完整，禁止合入\n\nUnity3080/32693实测，原Slot模板有TriggerListener但Click listeners=0，8个克隆各1。模板Start早于OnLoad补字段，故首格仍打不开详情。本MR临时转Draft，准备换为手册嵌套prefab的序列化引用修复；当前3行C#不能放行。现场证据见同案runtime/click-delegates.json。\n'
    r=request('PUT',f'/projects/2859/merge_requests/{iid}',{'title':title,'description':mr['description']+note})
    print(json.dumps({'iid':iid,'draft':r.get('draft',r.get('work_in_progress')),'state':r['state']},ensure_ascii=False))
