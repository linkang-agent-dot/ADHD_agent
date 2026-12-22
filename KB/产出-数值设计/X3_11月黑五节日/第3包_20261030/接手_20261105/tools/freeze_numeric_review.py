"""Create a local immutable review object with a temporary index; no branch/index/push mutation."""
from pathlib import Path
import os,json,subprocess,hashlib,sys,re
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
target='3632a379b6e160a12cc19377ee3330d533cc080b'
def run(*args,env=None,input=None):
 q=subprocess.run(['git','-C',str(W),*args],env=env,input=input,capture_output=True)
 if q.returncode:raise RuntimeError(q.stderr.decode('utf-8','replace'))
 return q.stdout
index=W/'.git';real_index=Path(run('rev-parse','--path-format=absolute','--git-path','index').decode().strip());index_sha=hashlib.sha256(real_index.read_bytes()).hexdigest()
paths=set(run('diff','--name-only','-z','HEAD').decode().strip('\0').split('\0'))|set(run('ls-files','--others','--exclude-standard','-z').decode().strip('\0').split('\0'))
paths=sorted(p for p in paths if p and (W/p).is_file() and '/ProtoGen/' not in p and not p.endswith('AllTableDataMd5.txt'))
tag=sys.argv[1] if len(sys.argv)>1 else 'v1';assert re.fullmatch('[A-Za-z0-9_]+',tag)
temporary=Path(f'D:/X3Export/slot-df-20261105/numeric-review-{tag}.index');assert not temporary.exists()
env=os.environ.copy();env['GIT_INDEX_FILE']=str(temporary);env['GIT_LFS_SKIP_SMUDGE']='1'
run('read-tree',target,env=env)
spec=E/f'snapshot_paths_{tag}.txt';spec.write_bytes(('\0'.join(paths)+'\0').encode('utf-8'))
run('add','--sparse','--pathspec-from-file='+str(spec),'--pathspec-file-nul',env=env)
tree=run('write-tree',env=env).decode().strip()
sha=run('commit-tree',tree,'-p',target,input='本地审查快照：老虎机数值配置v1（不变更分支，不推送）\n'.encode('utf-8')).decode().strip()
assert hashlib.sha256(real_index.read_bytes()).hexdigest()==index_sha
manifest={'target':target,'head_unchanged':run('rev-parse','HEAD').decode().strip(),'review_commit':sha,'tree':tree,'temporary_index':str(temporary),'real_index_sha256':index_sha,'pushed':False,'branch_changed':False,'paths':{p:hashlib.sha256((W/p).read_bytes()).hexdigest() for p in paths}}
(E/('review_snapshot.json' if tag=='v1' else f'review_snapshot_{tag}.json')).write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(sha)
