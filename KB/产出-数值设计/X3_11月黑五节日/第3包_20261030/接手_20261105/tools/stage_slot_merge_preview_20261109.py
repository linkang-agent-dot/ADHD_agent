"""Stage reviewed owned UI, create an unreferenced audit candidate, run official static gate."""
from pathlib import Path
import json,os,subprocess,hashlib
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
def git(*a,input=None):return subprocess.check_output(['git','-C',str(W),*a],env=env,input=input)
meta=json.loads((O/'开工基点.json').read_text(encoding='utf-8'));assert git('rev-parse','HEAD').decode().strip()==meta['HEAD'];assert git('rev-parse','MERGE_HEAD').decode().strip()==meta['pending_merge']
receipt=json.loads((R/'Unity实机_20261109/交付文件与SHA256.json').read_text(encoding='utf-8'))
for r in receipt['files']:assert hashlib.sha256((W/r['path']).read_bytes()).hexdigest()==r['sha256']
git('add','--sparse','--',*[r['path'] for r in receipt['files']])
tree=git('write-tree').decode().strip();message='Merge dev_festival 3cc61de into slot base; preserve reviewed v5 UI\n\nAudit-only candidate object; branch not advanced.\n'
candidate=git('commit-tree',tree,'-p',meta['HEAD'],'-p',meta['pending_merge'],input=message.encode()).decode().strip()
report={'tree':tree,'candidate_commit_unreferenced_for_audit_only':candidate,'parents':[meta['HEAD'],meta['pending_merge']],'actual_branch_commit_created':False}
(O/'旧合流_静态审计候选.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
cmd=['python','-X','utf8','gdconfig/scripts/pre_push_check.py','--dry-run',candidate,meta['pending_merge']]
p=subprocess.run(cmd,cwd=W,capture_output=True,env=env);(O/'旧合流_官方静态检查.log').write_bytes(p.stdout+p.stderr);report['official_static_exit']=p.returncode;(O/'旧合流_静态审计候选.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('Official static gate exit',p.returncode,'candidate',candidate,flush=True);assert p.returncode==0
