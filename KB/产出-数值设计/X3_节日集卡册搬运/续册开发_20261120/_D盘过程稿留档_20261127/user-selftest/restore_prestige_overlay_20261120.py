"""Restore only the explicitly authorized overlay, keeping new files in private rollback evidence."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
root=Path(r'D:\X3PrestigeMerge_Handbook_20261120\user-selftest');main=Path(r'C:\x3-project')
revision=sys.argv[1] if len(sys.argv)>1 else ''
suffix=('-'+revision) if revision else ''
baseline=json.loads((root/'file-baseline.json').read_text(encoding='utf-8'))
overlay=json.loads((root/'overlay-applied.json').read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git','-c','lfs.storage=D:/x3-lfs-cardbook-20261120','-C',str(main),*args],env=dict(os.environ,GIT_OPTIONAL_LOCKS='0'))
assert git('rev-parse','HEAD')==(root/'head-original.bin').read_bytes()
assert git('ls-files','-s','-z')==(root/'index-original.bin').read_bytes()
for rel,item in overlay.items():assert sha(main/rel)==item['sha256'],'Later source edit detected: '+rel
def classify(entry):
    rel,item=entry
    path=main/rel;assert not Path(rel).is_absolute() and '..' not in Path(rel).parts,rel
    if item['exists']:
        assert sha(root/'original'/rel)==item['sha256']
        return ('changed',rel) if not path.exists() or sha(path)!=item['sha256'] else ('same',rel)
    elif path.exists():
        assert rel in overlay,rel
        return 'new',rel
    return 'absent',rel
with ThreadPoolExecutor(max_workers=8) as pool: classified=list(pool.map(classify,baseline.items()))
changed=[rel for kind,rel in classified if kind=='changed'];new=[rel for kind,rel in classified if kind=='new']
(root/('restore-plan'+suffix+'.json')).write_text(json.dumps({'restore_from_backups':changed,'preserve_new_overlay_files_on_D':new},ensure_ascii=False,indent=2),encoding='utf-8')
for rel in changed:
    dest=main/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/'original'/rel,dest)
for rel in new:
    assert (main/rel).resolve().is_relative_to(main.resolve()),rel
    dest=root/('retired-overlay-files'+suffix)/rel;assert not dest.exists();dest.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(main/rel),str(dest))
def verify(entry):
    rel,item=entry
    return rel if item['exists'] and (not (main/rel).exists() or sha(main/rel)!=item['sha256']) else None
with ThreadPoolExecutor(max_workers=8) as pool:bad=[rel for rel in pool.map(verify,baseline.items()) if rel]
assert not bad,bad
receipt={'restored_existing_files':len(changed),'new_overlay_files_preserved_on_D':len(new),'baseline_files_checked':len(baseline),'file_mismatches':bad,'head_exact':git('rev-parse','HEAD')==(root/'head-original.bin').read_bytes(),'index_exact':git('ls-files','-s','-z')==(root/'index-original.bin').read_bytes(),'status_exact':git('status','--porcelain=v1','-z','--untracked-files=all')==(root/'status-original.bin').read_bytes()}
(root/('restore-files-receipt'+suffix+'.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt))
