from pathlib import Path
import json,subprocess
root=Path(__file__).parent;contexts=json.loads((root/'context-before.json').read_text(encoding='utf-8'))['contexts'];result={}
for name,c in contexts.items():
    w=Path(c['worktree']);evidence=root/name if name=='df' else root/'master-refresh-1933/master'
    receipt=json.loads((evidence/'push-receipt.json').read_text(encoding='utf-8'))
    def git(*a):return subprocess.check_output(['git','-C',str(w),*a]).decode().strip()
    head=git('rev-parse','HEAD');remote=git('ls-remote','--heads','origin','refs/heads/'+c['branch']).split()[0]
    assert head==remote==receipt['local_sha']
    status=git('status','--porcelain=v1','--untracked-files=no').splitlines()
    result[name]={'head':head,'remote':remote,'tracked_status_count':len(status),'tracked_status_examples':status[:2],'unmerged':git('diff','--name-only','--diff-filter=U').splitlines()}
(root/'final-git-check.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result))
