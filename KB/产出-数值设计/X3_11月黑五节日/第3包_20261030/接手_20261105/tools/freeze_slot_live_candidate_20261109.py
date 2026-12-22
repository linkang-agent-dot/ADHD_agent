"""Freeze current protected C# plus the reviewed overlay into an external Git index."""
from pathlib import Path
import json,subprocess,os,hashlib,sys
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project')
env=dict(os.environ,GIT_OPTIONAL_LOCKS='0',GIT_INDEX_FILE=str(P/'candidate.index'))
assert not (P/'candidate.index').exists()
def git(*a,input=None):return subprocess.check_output(['git','-C',str(M),*a],env=env,input=input)
git('read-tree','HEAD')
plan=json.loads((P/'plan.json').read_text(encoding='utf-8'));b=json.loads((P/'baseline.json').read_text(encoding='utf-8'))
paths={p:M/p for p in b['files'] if p.endswith(('.cs','.asmdef')) and (M/p).is_file()}
for row in plan['files']:
 if row['path'].endswith(('.cs','.asmdef')):
  assert not row['delete'],row
  paths[row['path']]=P/'staged'/row['path']
items=sorted(paths.items())
lines=''.join(json.dumps(f.as_posix(),ensure_ascii=False)+'\n' for p,f in items)
oids=git('hash-object','-w','--no-filters','--stdin-paths',input=lines.encode()).decode().splitlines();assert len(oids)==len(items)
git('update-index','--index-info',input=''.join(f'100644 {oid}\t{p}\n' for (p,f),oid in zip(items,oids)).encode())
tree=git('write-tree').decode().strip()
receipt={'frozen_tree':tree,'source_files':{p:{'source':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for p,f in items},'shared_main_written':False,'exit_codes':[]}
(D/'接入候选编译.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
inv=json.loads((R/'数值配置_v1_1502/client_offline/final_3632/invocation.json').read_text(encoding='utf-8'))
out=P/'client_offline';assert not out.exists()
for i,old in enumerate(inv['commands']):
 c=old.copy();c[c.index('--repo')+1]=str(M);c[c.index('--ref')+1]=tree;c[c.index('--out')+1]=str(out)
 with (D/f'接入候选_compile_phase{i}.log').open('wb') as log:p=subprocess.run(c,stdout=log,stderr=subprocess.STDOUT)
 receipt['exit_codes'].append(p.returncode);(D/'接入候选编译.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
 print('FROZEN_CLIENT_PHASE',i,p.returncode,flush=True)
 if p.returncode:raise SystemExit(p.returncode)
print('FROZEN_CLIENT_OK',tree,flush=True)
