import json,sys
from datetime import datetime
from pathlib import Path
R=Path(__file__).parent;sys.path.insert(0,str(R.parent))
from mr_ops import request
iid=int(sys.argv[1]) if len(sys.argv)>1 else 5953
expected={5953:'c24fd61b3bbd3f6b9362662112458d5763386f68',5954:'86482982f7dbfb9934203508e90cc29006ef80c9'}[iid]
route=f'/projects/2859/merge_requests/{iid}'
m=request('GET',route);assert m['state']=='opened' and not m['draft'] and m['sha']==expected
closed=request('PUT',route,{'state_event':'close'});assert closed['state']=='closed'
opened=request('PUT',route,{'state_event':'reopen'});assert opened['state']=='opened' and not opened['draft'] and opened['sha']==m['sha']
out={'at':datetime.now().isoformat(),'iid':iid,'sha':m['sha'],'action':'close then reopen to trigger MR webhook','state':opened['state'],'ai_report_confirmed':False}
(R/('ai-retrigger.json' if iid==5953 else 'ai-retrigger-df.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
