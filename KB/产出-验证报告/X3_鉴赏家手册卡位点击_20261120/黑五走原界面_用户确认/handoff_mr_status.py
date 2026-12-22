import json,sys
from pathlib import Path
R=Path(__file__).parent;sys.path.insert(0,str(R.parent))
from mr_ops import request
rows=[]
for iid in [5953,5954,5944,5941]:
    m=request('GET',f'/projects/2859/merge_requests/{iid}');notes=request('GET',f'/projects/2859/merge_requests/{iid}/notes?per_page=50&sort=desc');reports=[n for n in notes if n['author']['username']=='pf-robot' and 'AI 代码审查报告' in n['body']]
    rows.append({'iid':iid,'state':m['state'],'draft':m['draft'],'sha':m['sha'],'merged_at':m.get('merged_at'),'merge_user':(m.get('merge_user') or m.get('merged_by') or {}).get('username'),'latest_ai':None if not reports else {'id':reports[0]['id'],'created_at':reports[0]['created_at'],'updated_at':reports[0]['updated_at'],'summary':reports[0]['body'][:180]},'url':m['web_url']})
(R/'handoff-mr-status.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(rows,ensure_ascii=False))
