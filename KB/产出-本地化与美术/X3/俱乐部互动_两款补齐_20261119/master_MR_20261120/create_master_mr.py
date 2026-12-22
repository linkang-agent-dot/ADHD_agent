"""Open exactly one resource-only MR after verifying the actual pushed ref."""
from pathlib import Path
from datetime import datetime
import os,json,subprocess,time,urllib.parse,urllib.request

OUT=Path(__file__).parent
WT=Path(r'D:\X3Worktrees\club-two-skins-master-20261120')
BRANCH='feature/club-two-skins-master-20261120'
TITLE='X3NEW-俱乐部互动 哈妮黑金103603+赛米拉101705 专用动作补齐→master'
API='https://git.tap4fun.com/api/v4/'
token=os.environ.get('GITLAB_TAP4FUN_TOKEN')
assert token,'Use the already verified process/User environment credential; never print it.'

def api(path,method='GET',payload=None):
    data=json.dumps(payload,ensure_ascii=False).encode('utf-8') if payload is not None else None
    req=urllib.request.Request(API+path,data=data,method=method,headers={'PRIVATE-TOKEN':token,'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=45) as r:return json.load(r)

def git(*args):
    return subprocess.check_output(['git','-C',str(WT),*args],encoding='utf-8').strip()

assert git('branch','--show-current')==BRANCH
head=git('rev-parse','HEAD')
remote=git('ls-remote','origin','refs/heads/'+BRANCH).split()
assert remote and remote[0]==head,(remote,head)
server_branch=api('projects/2859/repository/branches/'+urllib.parse.quote(BRANCH,safe=''))
assert server_branch['commit']['id']==head
push=dict(at=datetime.now().astimezone().isoformat(),branch=BRANCH,local_sha=head,ls_remote_sha=remote[0],gitlab_branch_sha=server_branch['commit']['id'],push_verified=True)
(OUT/'push_verification.json').write_text(json.dumps(push,ensure_ascii=False,indent=2),encoding='utf-8')
query=urllib.parse.urlencode(dict(state='opened',source_branch=BRANCH,target_branch='master',per_page=100))
existing=api('projects/2859/merge_requests?'+query)
assert isinstance(existing,list) and len(existing)<=1
body=(OUT/'MR描述.md').read_text('utf-8')
if existing:
    mr=api('projects/2859/merge_requests/'+str(existing[0]['iid']))
    assert mr['title']==TITLE and mr['description'].replace('\r\n','\n').rstrip('\n')==body.replace('\r\n','\n').rstrip('\n'),'Existing MR differs; inspect rather than overwrite.'
else:
    mr=api('projects/2859/merge_requests','POST',dict(source_branch=BRANCH,target_branch='master',title=TITLE,description=body,remove_source_branch=False))
    (OUT/'mr_created_response.json').write_text(json.dumps(mr,ensure_ascii=False,indent=2),encoding='utf-8')
iid=mr['iid']
expected=json.loads((OUT.parent/'payload_expected_files.json').read_text('utf-8'))
for _ in range(10):
    readback=api(f'projects/2859/merge_requests/{iid}')
    changes=api(f'projects/2859/merge_requests/{iid}/changes')
    if changes.get('changes') and readback.get('sha')==head:break
    time.sleep(2)
assert readback['state']=='opened' and readback['target_branch']=='master' and readback['source_branch']==BRANCH
assert readback['sha']==head and readback['title']==TITLE
assert readback['description'].replace('\r\n','\n').rstrip('\n')==body.replace('\r\n','\n').rstrip('\n')
assert not readback.get('merge_when_pipeline_succeeds',False)
files=changes['changes'];assert len(files)==40 and {x['new_path'] for x in files}==set(expected)
assert all(x['new_file'] and not x['deleted_file'] and not x['renamed_file'] for x in files)
receipt=dict(at=datetime.now().astimezone().isoformat(),iid=iid,url=readback['web_url'],title=readback['title'],state=readback['state'],branch=BRANCH,target='master',commit=head,file_count=len(files),only_approved40=True,push_verified=True,auto_merge=False,merge_executed=False,master_merger='zhangli',unity_used=False,dlc_release_required=True,merge_status=readback.get('detailed_merge_status',readback.get('merge_status')),files=[x['new_path'] for x in files])
(OUT/'MR交付回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'mr_readback.json').write_text(json.dumps(readback,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in receipt.items() if k!='files'},ensure_ascii=False))
