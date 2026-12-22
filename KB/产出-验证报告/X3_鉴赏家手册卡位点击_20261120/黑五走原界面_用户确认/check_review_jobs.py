import json,sys
from pathlib import Path
R=Path(__file__).parent;sys.path.insert(0,str(R.parent))
from mr_ops import request
data={}
for tag,route in [('jobs','/projects/2859/pipelines/75745/jobs?per_page=100'),('statuses','/projects/2859/repository/commits/c24fd61b3bbd3f6b9362662112458d5763386f68/statuses?all=true&per_page=100')]:
    rows=request('GET',route);data[tag]=[{k:r.get(k) for k in ['id','name','status','description','target_url','web_url','created_at','started_at','finished_at']} for r in rows]
(R/'review-jobs-latest.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(data,ensure_ascii=False))
