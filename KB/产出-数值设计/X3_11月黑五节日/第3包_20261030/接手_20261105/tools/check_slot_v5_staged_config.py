"""Invoke official checks on a staged tree without inventing a merge commit."""
from pathlib import Path
import subprocess,sys,json,os
R=Path(__file__).resolve().parents[1];D=R/'界面接手实现_20261106'
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
os.chdir(W);sys.path.insert(0,str(W/'gdconfig/scripts'))
import pre_push_check as check
tree=subprocess.check_output(['git','write-tree']).decode().strip()
parents=['19b150d0ac6fde28247d39da8c4895d80497da9e','3cc61def0df120be16d53b48fe50c54344d50e94']
files=set()
for parent in parents:
    files.update(subprocess.check_output(['git','-c','core.quotepath=false','diff','--name-only',parent,tree,'--','gdconfig/tsv']).decode().splitlines())
issues=[]
for p in sorted(files):
    calls=[('schema',lambda:check.check_tsv_schema(p,parents[0],tree,parents[1])),
           ('reward_continuity',lambda:check.check_reward_id_continuity(p,tree)),
           ('reward_display_order',lambda:check.check_reward_display_order(p,tree)),
           ('constcfg_append',lambda:check.check_constcfg_middle_insertion(p,parents[1],tree)),
           ('integrity',lambda:check.check_tsv_integrity(p,tree,tuple(parents)))]
    for kind,fn in calls:
        issue=fn()
        if issue:issues.append({'check':kind,'issue':issue})
blocking=[x for x in issues if x['issue']['conflict_type'] in check.BLOCKING_CONFLICT_TYPES]
receipt={'tree':tree,'files_checked':len(files),'checks':['schema','Reward continuity','Reward DisplayOrder','ConstCfg append','integrity'],
         'issues':issues,'blocking':len(blocking),'not_run':['column conservation requiring approved 2-parent commit'],
         'notified_external_services':False}
(D/'暂存树_配置直接检查.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False));sys.exit(1 if blocking else 0)
