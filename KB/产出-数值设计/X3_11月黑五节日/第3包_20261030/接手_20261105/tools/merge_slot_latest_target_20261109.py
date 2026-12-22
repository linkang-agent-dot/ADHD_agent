from pathlib import Path
import subprocess,os,json,datetime
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');env=dict(os.environ,GIT_OPTIONAL_LOCKS='0',GIT_LFS_SKIP_SMUDGE='1')
def git(*a):return subprocess.check_output(['git','-C',str(W),*a],env=env)
head=git('rev-parse','HEAD').decode().strip();assert head=='ba491b8cbc3bf11f101ccd73196c1c1afca8b0ce';assert git('branch','--show-current').strip()==b'feature/bf-slot-v1-df-20261105';assert not git('status','--porcelain=v1','-uall').strip(),'Uncommitted changes; do not start another merge'
target=json.loads((O/'开工基点.json').read_text(encoding='utf-8'))['latest_target'];base=git('merge-base',head,target).decode().strip()
receipt={'at':datetime.datetime.now().astimezone().isoformat(),'ours':head,'target':target,'base':base};(O/'最新合流_基点.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
p=subprocess.run(['git','-C',str(W),'merge','--no-ff','--no-commit',target],capture_output=True,env=env);(O/'最新合流_merge.log').write_bytes(p.stdout+p.stderr);receipt.update(exit=p.returncode,conflicts=git('diff','--name-only','--diff-filter=U').decode().splitlines());(O/'最新合流_基点.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False),flush=True)
assert p.returncode in (0,1)
