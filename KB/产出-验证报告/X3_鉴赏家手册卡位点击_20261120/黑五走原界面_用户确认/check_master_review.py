import json,sys
from pathlib import Path
R=Path(__file__).parent;sys.path.insert(0,str(R.parent))
from mr_ops import request
m=request('GET','/projects/2859/merge_requests/5953')
notes=request('GET','/projects/2859/merge_requests/5953/notes?per_page=35&sort=desc')
out={'sha':m['sha'],'draft':m['draft'],'updated_at':m['updated_at'],'head_pipeline':m.get('head_pipeline'),'reviewers':m.get('reviewers'),'notes':[{'id':n['id'],'author':n['author']['username'],'at':n['created_at'],'system':n['system'],'body':n['body'][:3200]} for n in notes]}
(R/'review-status-latest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False))
