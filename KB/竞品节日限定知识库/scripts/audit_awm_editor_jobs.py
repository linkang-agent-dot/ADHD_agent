"""Read-only audit of this task's Editor jobs and recent active AWM jobs; never print commands."""
import json,re,subprocess
from datetime import datetime
from pathlib import Path
AWM=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe'
ROOT=Path(__file__).resolve().parent.parent
EDITOR_JOBS=['20261117-124627-5683ed','20261117-124736-c3e0b1','20261117-124923-c21d25']
TERMINAL={'passed','failed','error','canceled','cancelled','timeout','timed-out','expired','lost','skipped'}

def read(args):
    p=subprocess.run([AWM,*args],capture_output=True,text=True,encoding='utf-8',errors='replace')
    p.check_returncode();return json.loads(p.stdout)

def brief(job):
    return {k:job.get(k) for k in ['id','state','workspace','worker','finished','exitCode']}

def main():
    checked=[]
    for ident in EDITOR_JOBS:
        raw=read(['status',ident,'--json'])
        job=raw.get('job',raw) if isinstance(raw,dict) else raw
        assert isinstance(job,dict) and job.get('id')==ident
        checked.append(brief(job))
    recent=read(['jobs','--json','--limit','100']);assert isinstance(recent,list)
    workspace_jobs=read(['jobs','--json','--limit','100','--workspace','gamelab-la-display-20261117'])
    assert isinstance(workspace_jobs,list)
    active=[j for j in recent if j['state'] not in TERMINAL]
    editor_like=[]
    for j in active:
        command=j.get('command',[])
        text=' '.join(command) if isinstance(command,list) else str(command)
        if re.search(r'(?i)(Unity\.(exe|app)|-batchmode|-createProject|GameAppearanceProbe)',text):editor_like.append(brief(j))
    result={'checked_at':datetime.now().astimezone().isoformat(),'known_editor_jobs':checked,
        'known_editor_jobs_all_terminal':all(j['state'] in TERMINAL for j in checked),'recent_jobs_checked':len(recent),
        'editor_workspace_jobs':list(map(brief,workspace_jobs)),
        'editor_workspace_all_terminal':all(j['state'] in TERMINAL for j in workspace_jobs),
        'active_jobs':list(map(brief,active)),'active_editor_like_jobs':editor_like,
        'rule':'AWM Android/iOS only; no AWM Unity Editor including batchmode. Local isolated D: free RAM>=3GiB, one batch, quit after run; build/metadata use -nographics, actual rendering requires graphics; no retry after OS termination.',
        'mutations':0,'commands_and_environment_not_written':True}
    dest=ROOT/'美术资产/AWM_仅真机执行复核.json';dest.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
