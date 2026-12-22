"""Freeze and verify an existing staged two-parent merge; never edits Git files."""
import concurrent.futures, datetime, hashlib, json, os, subprocess, sys
from pathlib import Path
R=Path(r'D:\X3Worktrees\df11-dev-direct-20261104')
T=Path(r'C:\ADHD_agent\KB\方法论\tools')
P=Path(__file__).parent / sys.argv[1];P.mkdir(exist_ok=True)
static_target=sys.argv[2] if len(sys.argv)>2 else None
def git(*a):return subprocess.check_output(['git','-C',str(R),*a]).decode().strip()
ours,theirs,tree=git('rev-parse','HEAD'),git('rev-parse','MERGE_HEAD'),git('write-tree')
base=git('merge-base',ours,theirs)
assert not git('diff','--name-only','--diff-filter=U')
paths=sorted(set(git('diff','--name-only',base,ours,'--','gdconfig/tsv').splitlines())|set(git('diff','--name-only',base,theirs,'--','gdconfig/tsv').splitlines()))
paths=[x for x in paths if x.endswith('.tsv')]
frozen={'tree':tree,'ours':ours,'theirs':theirs,'base':base,'tables':paths}
(P/'frozen.json').write_text(json.dumps(frozen,ensure_ascii=False,indent=2),encoding='utf-8')
env=os.environ.copy();env['PYTHONIOENCODING']='utf-8';env['X3_CLIENT_ROOT']=str(R/'client')
obj=subprocess.check_output(['git','-C',str(R),'commit-tree',tree,'-p',ours,'-p',theirs],input=b'Validation only, do not publish\n').decode().strip()
frozen['validation_object']=obj
jobs={
 'ExportTable':(['python','-X','utf8','ExportTable.py'],R/'gdconfig'/'Tools'/'table_exporter'),
 'L1_lossaudit':(['python','-X','utf8',str(T/'x3_merge_lossaudit.py'),base,ours,theirs,'--repo',str(R)],R),
 'semantic':(['python','-X','utf8',str(T/'x3_merge_semantic_intent_audit.py'),'--repo',str(R),'--base',base,'--ours',theirs,'--theirs',ours,'--merged',tree,'--out',str(P/'semantic.json')]+[v for x in paths for v in ['--table',x]]+[v for i in range(100652,100657) for v in ['--union-cell','gdconfig/tsv/ActvOnline__ActvOnline.tsv:'+str(i)+':RechargePointPackWhitelist']]+[v for i in range(62911,62915) for v in ['--allow-remove-row','gdconfig/tsv/ActvTask__ActvTask.tsv:'+str(i)]],R),
 'static':(['python','-X','utf8',str(R/'gdconfig'/'scripts'/'pre_push_check.py'),'--dry-run',obj,static_target or theirs],R)}
def run(k,v):
 cmd,cwd=v;start=datetime.datetime.now().isoformat();q=subprocess.run(cmd,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (P/(k+'.log')).write_bytes(q.stdout)
 receipt={'exit_code':q.returncode,'start':start,'end':datetime.datetime.now().isoformat(),'log_sha256':hashlib.sha256(q.stdout).hexdigest(),'command':cmd}
 if k=='ExportTable':
  receipt['signatures']={x:x.encode() in q.stdout for x in ['protoc 编译成功','generate localization bytes success.','MD5 values generated']}
  receipt['Traceback']=b'Traceback' in q.stdout;receipt['Exception']=b'Exception' in q.stdout
 return k,receipt
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: results=dict(ex.map(lambda kv:run(*kv),jobs.items()))
frozen['results']=results;frozen['tree_after']=git('write-tree');assert frozen['tree_after']==tree
(P/'checks.json').write_text(json.dumps(frozen,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(frozen,ensure_ascii=False))
sys.exit(0 if all(x['exit_code']==0 for x in results.values()) else 1)
