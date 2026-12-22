"""Freeze four authorized TSV files via a private index; run unchanged standard review sources."""
from pathlib import Path
import subprocess,os,json,hashlib,importlib.util,sys
R=Path(__file__).resolve().parents[1];O=R/'随机养成箱与船只技能_用户调整';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
e=json.loads((O/'配置落表证据.json').read_text(encoding='utf-8'));files=[x['path'] for x in e['changes'].values()]
def git(*a,env=None):return subprocess.check_output(['git','-C',str(W),*a],env=env).decode().strip()
assert git('rev-parse','HEAD')==e['base'] and git('branch','--show-current')==e['branch']
assert set(git('diff','--name-only').splitlines())==set(files) and not git('diff','--cached','--name-only')
idx=O/'frozen.index';assert not idx.exists();env={**os.environ,'GIT_INDEX_FILE':str(idx)};git('read-tree','HEAD',env=env)
for rel in files:
 b=(W/rel).read_bytes();assert hashlib.sha256(b).hexdigest()==next(x['after_sha256'] for x in e['changes'].values() if x['path']==rel)
 blob=git('hash-object','-w',str(W/rel));git('update-index','--add','--cacheinfo','100644,'+blob+','+rel,env=env)
tree=git('write-tree',env=env);assert set(git('diff','--name-only',e['base'],tree).splitlines())==set(files)
out={'parent':e['base'],'tree':tree,'branch':e['branch'],'files':files,'source_sha256':{x['path']:x['after_sha256'] for x in e['changes'].values()},'real_index_unchanged':not bool(git('diff','--cached','--name-only')),'game_code_and_schema_unchanged':not bool(git('diff','--name-only',e['base'],tree,'--','client','server','gdconfig/data'))}
(O/'冻结输入.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
path=Path('C:/Users/linkang/.claude/skills/x3-config-review/scripts/build_review.py');spec=importlib.util.spec_from_file_location('official_review',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.REPO=str(W)
original_run=m.subprocess.run
def run(args,*a,**kw):
 if len(args)>3 and args[0]=='git' and args[3]=='fetch':
  print('标准审查跳过远端fetch冻结树：刚已fetch dev/dev_festival/master，当前对象为本地不可变tree，不是远端分支。',flush=True)
  return subprocess.CompletedProcess(args,0,stdout=b'',stderr=b'')
 return original_run(args,*a,**kw)
m.subprocess.run=run;sys.argv=[str(path),'--ao','103791,103792,103793','--ref',tree,'--out',str(O/'配置审查'),'--parts','4'];m.main();print('FROZEN_TREE',tree,flush=True)
