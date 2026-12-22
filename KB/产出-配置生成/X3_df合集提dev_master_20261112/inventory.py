import json, os, subprocess, urllib.request, winreg
from pathlib import Path

ROOT=Path(__file__).resolve().parent
REPO=r'C:\x3-project'
IDS=[5194,5441,5450,5451,5465,5350,5327,5471,5466,5478]
token=os.environ.get('GITLAB_TAP4FUN_TOKEN')
if not token:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:
        token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
def git(*args):
    return subprocess.check_output(['git','-C',REPO,*args]).decode('utf-8').strip()
def api(path):
    req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,headers={'PRIVATE-TOKEN':token})
    with urllib.request.urlopen(req,timeout=90) as r:return json.load(r)
tips={b:git('rev-parse','origin/'+b) for b in ['dev','master','dev_festival']}
result={'tips':tips,'mrs':[]}
for iid in IDS:
    m=api(f'merge_requests/{iid}')
    merge=m.get('merge_commit_sha')
    assert m['state']=='merged' and merge,(iid,m['state'],merge)
    base=git('rev-parse',merge+'^1')
    files=git('diff','--name-only',base,merge).splitlines()
    entry={k:m.get(k) for k in ['iid','title','state','sha','merge_commit_sha','target_branch','merged_at','diff_refs','web_url']}
    entry.update(base=base,files=files)
    result['mrs'].append(entry)
    (ROOT/'source_mrs.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f"!{iid} {merge[:12]} files={len(files)} tsv={len([f for f in files if f.startswith('gdconfig/tsv/')])} {m['title']}",flush=True)
for iid in [5443,5456,5467,5472]:
    m=api(f'merge_requests/{iid}')
    print('existing dev MR',iid,m['state'],m.get('sha','')[:12],flush=True)
    result.setdefault('existing_dev_mrs',[]).append({k:m.get(k) for k in ['iid','title','state','sha','merge_commit_sha','merged_at','target_branch']})
(ROOT/'source_mrs.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('tips',json.dumps(tips))
