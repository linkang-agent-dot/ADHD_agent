"""Delete only exact listed duplicate encoder dependencies after explicit approval."""
import argparse,json,hashlib,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
ROOT=Path('E:/CompetitorRender/SSCity_01a1f316_20261120').resolve()
ap=argparse.ArgumentParser();ap.add_argument('--plan',required=True);ap.add_argument('--receipt',required=True);ap.add_argument('--authority',required=True);args=ap.parse_args()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as stream:
        for chunk in iter(lambda:stream.read(2**20),b''):h.update(chunk)
    return h.hexdigest()
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
plan_path=Path(args.plan);receipt_path=Path(args.receipt)
assert receipt_path.drive.upper()=='D:' and not receipt_path.exists()
plan=read(plan_path);files=plan['candidate_files'];assert files and len(files)==plan['candidate_count']
closed=read(A/'已批闭集_最新.json');approved=set(closed['completed_ids']);online=set();evidence=[]
for path in (R/'美术资产').glob('SS*线上交付*.json'):
    receipt=read(path)
    if receipt.get('result')!='PASS':continue
    policy_path=Path(receipt['approved_scope']);assert sha(policy_path)==receipt['approved_scope_sha256']
    policy=read(policy_path);keys=set(receipt['keys']);assert keys<=set(policy['approved_keys'])
    source=Path(policy['source_manifest_snapshot']);assert sha(source)==policy['source_manifest_snapshot_SHA']
    online|={key.rsplit('-',1)[1] for key in keys if key.startswith('State_of_Survival-skin-')}
    evidence.append({'path':str(path),'sha256':sha(path),'keys':sorted(keys)})
targets={Path(row['path']).resolve() for row in files};assert len(targets)==len(files)
masters={Path(row['retained_identical_master']).resolve() for row in files};assert not targets&masters
master_hash={};ids=set()
# Complete all approval, path and byte checks before the first deletion.
for row in files:
    path=Path(row['path']);resolved=path.resolve();assert path.is_file() and not path.is_symlink()
    relative=resolved.relative_to(ROOT);assert relative.parts[0]=='导出输入' and relative.parts[-2] in ['tools','wheels']
    assert path.suffix.lower() in ['.exe','.whl'] and resolved not in masters
    batch=Path(row['batch_input']);assert sha(batch)==row['batch_sha256']
    batch_ids={str(x['id']) for x in read(batch)['runs']};assert batch_ids==set(row['batch_ids']) and batch_ids<=approved&online
    assert path.stat().st_size==row['bytes'] and sha(path)==row['sha256']
    master=Path(row['retained_identical_master']).resolve();assert master.is_file()
    if master not in master_hash:master_hash[master]=sha(master)
    assert row['sha256']==row['retained_master_sha256']==master_hash[master]
    ids|=batch_ids
before={str(p):{'bytes':p.stat().st_size,'mtime_ns':p.stat().st_mtime_ns} for p in ROOT.rglob('*') if p.is_file() and p.resolve() not in targets}
receipt={'started_at':datetime.now().astimezone().isoformat(),'authority':args.authority,'plan':str(plan_path),'plan_sha256':sha(plan_path),'root':str(ROOT),'ids':sorted(ids),'online_approval_evidence':evidence,'free_GiB_before':{d:shutil.disk_usage(d+':/').free/2**30 for d in 'CDE'},'deleted_files':[],'deleted_bytes':0,'kept_file_count':len(before),'moved_files':0,'state':'preflight passed; deleting only55 listed staged exe/whl dependencies'}
write(receipt_path,receipt)
for row in files:
    path=Path(row['path']);assert path.resolve().is_relative_to(ROOT)
    path.unlink();receipt['deleted_files'].append({'path':str(path),'bytes':row['bytes'],'sha256':row['sha256'],'batch_ids':row['batch_ids']});receipt['deleted_bytes']+=row['bytes']
    write(receipt_path,receipt)
assert all(not path.exists() for path in targets)
changed=[]
for name,info in before.items():
    path=Path(name)
    if not path.is_file() or path.stat().st_size!=info['bytes'] or path.stat().st_mtime_ns!=info['mtime_ns']:changed.append(name)
receipt.update(finished_at=datetime.now().astimezone().isoformat(),free_GiB_after={d:shutil.disk_usage(d+':/').free/2**30 for d in 'CDE'},deleted_GiB=receipt['deleted_bytes']/2**30,protected_remaining_files_changed=changed,all_targets_absent=True,retained_masters_present=all(p.is_file() for p in masters),state='completed' if not changed else 'deletion completed; other-file metadata changes need review')
write(receipt_path,receipt);assert not changed,changed
print(json.dumps({k:receipt[k] for k in ['state','ids','deleted_bytes','deleted_GiB','kept_file_count','free_GiB_before','free_GiB_after','protected_remaining_files_changed']},ensure_ascii=False))
