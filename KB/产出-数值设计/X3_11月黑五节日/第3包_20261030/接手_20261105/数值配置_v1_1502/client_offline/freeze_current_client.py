"""Freeze changed client C#/asmdef into a private index; never write WT files/index."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

ap=argparse.ArgumentParser(__doc__)
ap.add_argument('--out',required=True)
a=ap.parse_args()
repo=Path(r'D:\X3Worktrees\bf-slot-df-b776-20261105')
out=Path(a.out).resolve()
assert out.is_relative_to(Path(__file__).resolve().parent)
out.mkdir(parents=True,exist_ok=True)
assert not (out/'input_manifest.json').exists(),'Use a new evidence directory'

def git(*args,env=None,input=None):
    return subprocess.check_output(['git','-C',str(repo),*args],env=env,input=input).decode('utf-8').strip()

branch=git('branch','--show-current')
assert branch=='work/bf-slot-df-b776-20261105',branch
head=git('rev-parse','HEAD')
changes=set(filter(None,git('diff','HEAD','--name-only','-z','--','client').split('\0')))
changes|=set(filter(None,git('ls-files','--others','--exclude-standard','-z','--','client').split('\0')))
env=os.environ.copy()
env['GIT_INDEX_FILE']=str(out/'frozen.index')
git('read-tree','HEAD',env=env)
overlays=[]
for rel in sorted(changes):
    if not rel.endswith(('.cs','.asmdef')):
        continue
    path=repo/rel
    if path.is_file():
        raw=path.read_bytes()
        digest=hashlib.sha256(raw).hexdigest()
        blob=git('hash-object','-w','--stdin',input=raw)
        git('update-index','--add','--cacheinfo',f'100644,{blob},{rel}',env=env)
        overlays.append({'path':rel,'sha256':digest,'blob':blob})
    else:
        git('update-index','--force-remove','--',rel,env=env)
        overlays.append({'path':rel,'deleted':True})
for row in overlays:
    path=repo/row['path']
    assert (not path.exists()) if row.get('deleted') else hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'],row
tree=git('write-tree',env=env)
paths=['client/Assets/Scripts','client/Assets/TFWConfig','client/Assets/TFWCore/Script','client/Assets/TFWCore/Script/UIExtensions/LoopScrollRect/Runtime','client/Packages/com.tfw.protobuf@1.0.1/Protobuf/protobuf-net']
old='3517593cd6df1972a42a6a01869e4f1d42dda903'
comparison=[{'path':p,'input_subtree':git('rev-parse',f'{tree}:{p}'),'previous_success_subtree':git('rev-parse',f'{old}:{p}')} for p in paths]
report={'branch':branch,'head':head,'frozen_tree':tree,'note':'Temporary index; overlay current changed/untracked .cs/.asmdef only, actual WT index untouched','overlays':overlays,'dependency_source_comparison':comparison}
(out/'input_manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'branch':branch,'head':head,'frozen_tree':tree,'source_overlays':len(overlays),'dependencies':comparison},ensure_ascii=False,indent=2))
