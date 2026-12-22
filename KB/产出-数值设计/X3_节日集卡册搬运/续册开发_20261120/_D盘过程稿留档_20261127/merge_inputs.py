from pathlib import Path
from datetime import datetime
import json,os,subprocess,time
root=Path(__file__).parent
ctx=json.loads((root/'context-before.json').read_text(encoding='utf-8'))['contexts']
results={}
for label,c in ctx.items():
    w=Path(c['worktree']);out=root/label;out.mkdir(exist_ok=True)
    env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='1')
    def git(*a):return subprocess.check_output(['git','-C',str(w),*a],env=env).decode('utf-8').strip()
    assert git('rev-parse','HEAD')==c['ours']
    assert not git('diff','--name-only') and not git('diff','--cached','--name-only')
    backup='backup/cardbook-prestige-'+label+'-before-handbook-20261120'
    subprocess.run(['git','-C',str(w),'branch',backup,c['ours']],env=env,check=True)
    started=time.time()
    with (out/'merge.log').open('w',encoding='utf-8') as f:
        p=subprocess.run(['git','-C',str(w),'merge','--no-ff','--no-commit',c['target']],stdout=f,stderr=subprocess.STDOUT,env=env)
    assert p.returncode in [0,1],p.returncode
    unmerged=git('diff','--name-only','--diff-filter=U').splitlines()
    pending=w/'gdconfig/scripts/.merge_conflicts_pending.json'
    if pending.exists() and pending.stat().st_mtime>=started-1:(out/'driver-pending.json').write_bytes(pending.read_bytes())
    results[label]={'at':datetime.now().isoformat(),'merge_exit':p.returncode,'backup':backup,'unmerged':unmerged,'pending_driver_report':(out/'driver-pending.json').exists()}
    (root/'merge-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'label':label,**results[label]},ensure_ascii=False),flush=True)
