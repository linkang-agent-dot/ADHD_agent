"""Freeze current merge coordinates and audit without modifying any source."""
from pathlib import Path
import json,os,subprocess,datetime,hashlib
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';O.mkdir(exist_ok=True);W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
def git(*a):return subprocess.check_output(['git','-C',str(W),*a],env=env)
head=git('rev-parse','HEAD').decode().strip();mh=git('rev-parse','MERGE_HEAD').decode().strip();target=git('rev-parse','origin/dev_festival').decode().strip();base=git('merge-base',head,mh).decode().strip()
assert git('branch','--show-current').strip()==b'feature/bf-slot-v1-df-20261105'
assert git('config','--get','merge.tsv3way.driver').strip()
assert not git('diff','--name-only','--diff-filter=U').strip()
meta={'at':datetime.datetime.now().astimezone().isoformat(),'WT':str(W),'HEAD':head,'pending_merge':mh,'merge_base':base,'latest_target':target,'index_tree':git('write-tree').decode().strip(),'remote_source':git('rev-parse','origin/feature/bf-slot-v1-df-20261105').decode().strip(),'staged_paths':git('diff','--cached','--name-only').decode().splitlines(),'unstaged_paths':git('diff','--name-only').decode().splitlines(),'untracked':git('ls-files','--others','--exclude-standard').decode().splitlines()}
(O/'开工基点.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
jobs=[('旧合流_L1双向丢行',[str(Path('C:/ADHD_agent/KB/方法论/tools/x3_merge_lossaudit.py')),base,head,mh,'--repo',str(W)]),('旧合流_Reward整组裁决',['C:/ADHD_agent/KB/方法论/tools/x3_merge_reward_group_resolve.py','--repo',str(W),'--file','gdconfig/tsv/Reward__Reward.tsv','--base',base,'--ours',head,'--theirs',mh])]
for name,args in jobs:
 r=subprocess.run(['python','-X','utf8',*args],capture_output=True,env=env,cwd=W);p=O/(name+'.log');p.write_bytes(r.stdout+r.stderr);print(name,'exit',r.returncode,'log',p,flush=True);assert r.returncode==0
print(json.dumps({'HEAD':head,'pending_merge':mh,'latest_target':target,'staged_count':len(meta['staged_paths']),'UI_unstaged':len(meta['unstaged_paths']),'untracked':meta['untracked']},ensure_ascii=False),flush=True)
