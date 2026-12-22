import json,urllib.request,winreg
from pathlib import Path
here=Path(__file__).resolve().parent/'restore8501'
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
for iid in [5483,5490,5492]:
    req=urllib.request.Request(f'https://git.tap4fun.com/api/v4/projects/2859/merge_requests/{iid}?with_merge_status_recheck=true',headers={'PRIVATE-TOKEN':token})
    with urllib.request.urlopen(req,timeout=60) as r:m=json.load(r)
    (here/f'MR{iid}_latest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:m.get(k) for k in ['iid','state','sha','draft','merge_commit_sha','merged_at','source_branch','target_branch','has_conflicts','merge_status','detailed_merge_status']},ensure_ascii=False))
