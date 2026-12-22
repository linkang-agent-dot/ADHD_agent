import json,urllib.request,winreg,difflib
from pathlib import Path
here=Path(__file__).resolve().parent
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/merge_requests?state=opened&source_branch=feature%2Fbf-df-sync-dev-20261112',headers={'PRIVATE-TOKEN':token})
with urllib.request.urlopen(req,timeout=90) as r:m=json.load(r)
assert len(m)==1;m=m[0]
(here/f"MR{m['iid']}_remote.json").write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
expected=(here/'dev_mr_description.md').read_text(encoding='utf-8');actual=m['description']
print(json.dumps({'iid':m['iid'],'url':m['web_url'],'sha':m['sha'],'has_conflicts':m['has_conflicts'],'merge_status':m['merge_status'],'expected_len':len(expected),'actual_len':len(actual),'expected_end':repr(expected[-20:]),'actual_end':repr(actual[-20:]),'same_after_strip':expected.strip()==actual.strip()},ensure_ascii=False))
for l in list(difflib.unified_diff(expected.splitlines(),actual.splitlines()))[:12]:print(l)
