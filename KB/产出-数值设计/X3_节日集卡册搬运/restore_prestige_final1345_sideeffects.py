"""Restore only unrelated tracked generated outputs made by this run; originals retained in official export dirs."""
from pathlib import Path
import subprocess,json,os
out=Path(__file__).parent/'续册开发_20261120/定案_1345'
receipt={}
for label,name,base in [('df','cardbook-prestige-20261120','c9f29fb577bb39ccaa5570e15187ce86cdddbcb5'),('master','cardbook-prestige-master-20261120','277e60170f78f37bee7d3eb047afdad890ed7ebb')]:
    w=Path(r'D:\X3Worktrees')/name
    def git(*args):return subprocess.check_output(['git','-C',str(w),*args])
    assert git('branch','--show-current').decode().strip()=='feature/'+name
    assert not git('diff','--cached','--name-only')
    own=set(git('diff','--name-only',base,'HEAD').decode().splitlines())
    entries=[e for e in git('status','--porcelain=v1','-z','--untracked-files=no').decode().split('\0') if e]
    restore=[];leave=[]
    for e in entries:
        rel=e[3:]
        if e[:2]==' M' and rel.startswith(('client/Assets/Res/Config/ProtoGen/','client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/')) and rel not in own:restore.append(rel)
        else:leave.append(e)
    if restore:subprocess.run(['git','-C',str(w),'restore','--worktree','--',*restore],env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='1'),check=True)
    receipt[label]={'restored_own_unrelated_generated_paths':restore,'untouched':leave,'status':git('status','--porcelain=v1','--untracked-files=all').decode()}
(out/'无关导表输出还原.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:{'restored':len(v['restored_own_unrelated_generated_paths']),'status':v['status'],'untouched':v['untouched']} for k,v in receipt.items()},ensure_ascii=False))
