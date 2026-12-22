"""Materialize an existing feature worktree for Unity without copying main source changes.

Only missing LFS payloads may be reused from the reference checkout, after OID checks.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

p=argparse.ArgumentParser()
p.add_argument('--repo',type=Path,required=True)
p.add_argument('--reference-client',type=Path,required=True)
p.add_argument('--dependencies',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
def git(*args):return subprocess.check_output(['git','-C',str(a.repo),*args])
roots=git('ls-tree','-d','--name-only','HEAD:client/Assets').decode().splitlines()
dirs=['client/Assets/'+n for n in roots if n not in ['Res','Screenshots','AcTemp']]
dirs+=['client/Packages','client/ProjectSettings','client/GooglePackages']
env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='1')
print('Expanding isolated source directories',flush=True)
subprocess.run(['git','-C',str(a.repo),'sparse-checkout','add',*dirs],env=env,check=True)
deps=json.loads(a.dependencies.read_text(encoding='utf-8'))
if isinstance(deps,str):deps=json.loads(deps)
needed=set()
for name in deps:
    if not name.startswith('Assets/'):continue
    needed.add(name);needed.add(name+'.meta')
    parent=Path(name).parent
    while parent.as_posix() not in ['Assets','.']:
        needed.add(parent.as_posix()+'.meta');parent=parent.parent
reused=[];unavailable=[]
def materialize(relative,content):
    target=a.repo/'client'/relative
    match=re.search(rb'^oid sha256:([a-f0-9]{64})$',content,re.M)
    if not match:
        if not target.exists():
            target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(content)
        return
    reference=a.reference_client/relative
    if not reference.is_file():unavailable.append(relative);return
    print('Verify binary',relative,flush=True)
    raw=reference.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=match[1].decode():unavailable.append(relative);return
    target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);reused.append(relative)
for name in sorted(needed):
    result=subprocess.run(['git','-C',str(a.repo),'show','HEAD:client/'+name],capture_output=True)
    if result.returncode==0:materialize(name,result.stdout)
    elif not (a.repo/'client'/name).exists():unavailable.append(name)
for folder in dirs:
    print('Inspect',folder,flush=True)
    root=a.repo/folder
    if not root.is_dir():continue
    for file in root.rglob('*'):
        if not file.is_file():continue
        if file.stat().st_size>200:continue
        with file.open('rb') as stream:prefix=stream.read(200)
        if prefix.startswith(b'version https://git-lfs.github.com/spec/v1'):
            materialize(file.relative_to(a.repo/'client').as_posix(),prefix)
summary={'source_commit':git('rev-parse','HEAD').decode().strip(),'reference':'OID-checked binary payloads only',
         'expanded_dirs':dirs,'dependencies':len(deps),'reused_lfs':reused,'unavailable':unavailable}
(a.out/'isolated_unity_materialization.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'dependencies':len(deps),'reused_lfs':len(reused),'unavailable':len(unavailable)}))
if unavailable:print('\n'.join(unavailable[:25]));raise SystemExit(2)
