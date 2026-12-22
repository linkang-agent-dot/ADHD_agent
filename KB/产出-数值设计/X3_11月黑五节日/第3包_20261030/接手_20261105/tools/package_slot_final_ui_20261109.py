"""Archive only owned final UI files; preserve the pending merge and other owners."""
from pathlib import Path
import json,hashlib,subprocess,os,zipfile,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
mapping=json.loads((D/'字号终验回归_源与画面映射.json').read_text(encoding='utf-8'));paths={Path(p).relative_to(W).as_posix() for p in mapping['targets']}
paths.update(['client/Assets/Editor/Config/DisplayKey/Display_Item.asset','client/Assets/Res/Config/DisplayKey/Path_Item.asset','client/Assets/Res/UI/Spirits/ItemIcons/icon_item_bf_celeste_growthbox.png','client/Assets/Res/UI/Spirits/ItemIcons/icon_item_bf_celeste_growthbox.png.meta'])
paths.update(p.relative_to(W).as_posix() for p in (W/'client/Assets/Res/UI/Spirits/SlotMachine').glob('*.png.meta'))
env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
def git(*a):return subprocess.check_output(['git','-C',str(W),*a],env=env)
assert git('branch','--show-current').decode().strip()=='feature/bf-slot-v1-df-20261105'
assert not git('diff','--name-only','--diff-filter=U').strip()
frozen='557c164da06c95cbd315b16a188a84e160d5c6d8';assert git('cat-file','-t',frozen).strip()==b'tree'
rows=[]
for rel in sorted(paths):
 p=W/rel;assert p.is_file();rows.append({'path':rel,'source':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
archive=D/'UI最终文件_20261109.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for r in rows:z.write(W/r['path'],r['path'])
patch=D/'UI最终增量_对已编译冻结树.patch';patch.write_bytes(git('diff',frozen,'--binary','--',*sorted(paths)))
receipt={'at':datetime.datetime.now().astimezone().isoformat(),'purpose':'leader review; not a standalone deployment package','branch':git('branch','--show-current').decode().strip(),'HEAD':git('rev-parse','HEAD').decode().strip(),'pending_merge':git('rev-parse','MERGE_HEAD').decode().strip(),'compiled_integration_base':frozen,'unmerged_entries':False,'new_commit_or_push_this_round':False,'archive':str(archive),'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'patch':str(patch),'untracked_growthbox_png_included_in_zip':True,'files':rows,'warning':'Do not reset/stash/cherry-pick pending merge. Base includes required dev_festival integration and UI checkpoint19b; ZIP is only final owned overlay.'}
(D/'交付文件与SHA256.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('Owned UI files archived:',len(rows),'pending merge preserved',flush=True)
