"""User14:50 approved cleanup of own finished renders; no source/host/media deletion."""
from pathlib import Path
from datetime import datetime
import hashlib,json,shutil,os
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
O=Path('D:/CompetitorRender/SSCity_01a1f316_20261120/清理完成渲染目录_1450')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
roots=[p.resolve() for p in Path('E:/CompetitorRender').iterdir() if p.is_dir() and '01a1f316' in p.name]
assert len(roots)==4 and all(p.parent==Path('E:/CompetitorRender') for p in roots)
assert not (O/'执行回执.json').exists(),'One-time cleanup already executed'
jobs=read(O/'最新AWM作业只读快照.json');active=[j for j in jobs if j['state'] not in ['passed','failed','cancelled','canceled','completed','succeeded']]
assert not [j for j in active if '01a1f316' in j.get('workspace','')]
approved={row['id']:row for row in read(A/'leader已批_汇总/manifest.json')['records']};online=set();approval_receipts=[]
for p in (R/'美术资产').glob('SS*线上交付*.json'):
    j=read(p)
    if j.get('result')!='PASS':continue
    scope=Path(j['approved_scope']);assert sha(scope)==j['approved_scope_sha256'];scopej=read(scope)
    src=Path(scopej['source_manifest_snapshot']);assert sha(src)==scopej['source_manifest_snapshot_SHA']
    assert set(j['keys'])<=set(scopej['approved_keys'])
    online|={k.rsplit('-',1)[1] for k in j['keys'] if k.startswith('State_of_Survival-skin-')}
    approval_receipts.append({'path':str(p),'sha256':sha(p),'keys':j['keys']})
inventory=read(O/'只读清点.json');candidates=[];skipped=[]
for item in inventory['frame_directories']:
    folder=Path(item['directory']);root=Path(item['root']).resolve();assert root in roots
    rel=folder.resolve().relative_to(root);parts=rel.parts;assert parts[-1]=='frames' and 'out' in parts
    sid=parts[parts.index('out')+1]
    if root.name.startswith('SSCity'):
        if sid not in approved or sid not in online:
            skipped.append({'directory':str(folder),'id':sid,'reason':'unapproved/unpublished/transferred or still pending; retain'});continue
        assert rel.parts[0]=='原生作业'
        assert all(Path(approved[sid][k]['path']).is_file() for k in ['cover','detail','mp4'])
        category='SS approved online old raw PNG/JPG frames'
    else:
        # The inventory found only the old A/B/C/D_0408 and failed Wide16068_R2 captures.
        assert root.name.startswith('LWFrontTransfer') and parts[0]=='原生暂存'
        assert parts[1] in ['A_0408','B_0408','C_0408','D_0408','Wide16068_R2']
        category='LW finished old render frames only; V28 source closure/host retained'
    for p in folder.iterdir():
        if not p.is_file() or p.suffix.lower() not in ['.png','.jpg','.jpeg']:continue
        assert p.name.startswith('frame_') and not p.is_symlink()
        candidates.append({'path':str(p),'root':str(root),'id':sid,'bytes':p.stat().st_size,'mtime_ns':p.stat().st_mtime_ns,'category':category})
# Remaining all-approved SS encoder inputs: remove only exact duplicated tools/wheels.
ssroot=next(p for p in roots if p.name.startswith('SSCity'));allapproved=approved.keys()&online
canonical={}
masters=[Path(shutil.which('ffmpeg'))] if shutil.which('ffmpeg') else []
for name in ['编码依赖_cp39','编码依赖_cp310']:
    masters.extend(p for p in (ssroot/name).iterdir() if p.is_file())
for p in masters:canonical[(p.name.lower(),p.stat().st_size)]=(p,sha(p))
for folder in (ssroot/'导出输入').iterdir():
    batch=folder/'batch.json'
    if not folder.is_dir() or not batch.exists():continue
    ids={str(row['id']) for row in read(batch)['runs']}
    if not ids or not ids<=allapproved:continue
    for part in ['tools','wheels']:
        if not (folder/part).is_dir():continue
        for p in (folder/part).iterdir():
            if not p.is_file() or p.suffix.lower() not in ['.exe','.whl']:continue
            master=canonical.get((p.name.lower(),p.stat().st_size))
            if not master or sha(p)!=master[1]:continue
            candidates.append({'path':str(p),'root':str(ssroot),'ids':sorted(ids),'bytes':p.stat().st_size,'mtime_ns':p.stat().st_mtime_ns,'category':'SS newly online all-ID batch duplicated encoding dependencies','retained_identical_master':str(master[0]),'sha256':master[1]})
targets={Path(row['path']).resolve() for row in candidates};assert len(targets)==len(candidates)
for row in candidates:
    p=Path(row['path']);root=Path(row['root']);assert p.resolve().is_relative_to(root) and root in roots
    assert not p.is_symlink() and p.stat().st_size==row['bytes'] and p.stat().st_mtime_ns==row['mtime_ns']
    if row['category'].startswith('LW'):assert p.suffix.lower() in ['.png','.jpg','.jpeg']
before={str(p):{'bytes':p.stat().st_size,'mtime_ns':p.stat().st_mtime_ns} for root in roots for p in root.rglob('*') if p.is_file() and p.resolve() not in targets}
receipt={'started_at':datetime.now().astimezone().isoformat(),'authority':'User-forwarded leader14:50 explicit user authorization; no further approval needed','roots':[str(p) for p in roots],'D_fromE_own_roots':inventory['D_migrated_own_dirs'],'approval_receipts':approval_receipts,'no_own_active_jobs_in_fresh_snapshot':True,'active_job_snapshot':str(O/'最新AWM作业只读快照.json'),'candidates':candidates,'skipped_directories':skipped,'kept_other_files':len(before),'deleted':[],'deleted_bytes':0,'free_GiB_before':{d:shutil.disk_usage(d+':/').free/2**30 for d in 'CDE'},'state':'preflight passed'}
write(O/'执行回执.json',receipt)
for row in candidates:
    p=Path(row['path']);assert p.resolve().is_relative_to(Path(row['root'])) and '01a1f316' in Path(row['root']).name
    p.unlink();receipt['deleted'].append(row);receipt['deleted_bytes']+=row['bytes']
# Do not remove directories: preserved metadata/source files remain in original locations.
changed=[name for name,meta in before.items() if not Path(name).is_file() or Path(name).stat().st_size!=meta['bytes'] or Path(name).stat().st_mtime_ns!=meta['mtime_ns']]
receipt.update(finished_at=datetime.now().astimezone().isoformat(),deleted_file_count=len(candidates),deleted_logical_GiB=receipt['deleted_bytes']/2**30,free_GiB_after={d:shutil.disk_usage(d+':/').free/2**30 for d in 'CDE'},protected_file_metadata_changes=changed,all_targets_absent=all(not p.exists() for p in targets),state='completed' if not changed else 'completed with external metadata changes to inspect')
receipt['E_net_free_change_GiB']=receipt['free_GiB_after']['E']-receipt['free_GiB_before']['E']
write(O/'执行回执.json',receipt);assert not changed,changed
print(json.dumps({k:receipt[k] for k in ['state','deleted_file_count','deleted_logical_GiB','E_net_free_change_GiB','free_GiB_after','kept_other_files','protected_file_metadata_changes']},ensure_ascii=False))
