"""Leader15:38 authorizes old frame ZIP cleanup for exact approved+online SS IDs."""
import json,hashlib,shutil,zipfile,argparse
from ss_online_receipt_sources import resolve_receipt
from pathlib import Path,PurePosixPath
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
ROOT=Path('E:/CompetitorRender/SSCity_01a1f316_20261120').resolve()
parser=argparse.ArgumentParser();parser.add_argument('--output',default='D:/CompetitorRender/SSCity_01a1f316_20261120/清理已上线原帧ZIP_1538');parser.add_argument('--ids',help='Limit to an exact newly published batch');args=parser.parse_args()
requested=set(args.ids.split(',')) if args.ids else None
OUT=Path(args.output);assert OUT.resolve().is_relative_to(Path('D:/CompetitorRender/SSCity_01a1f316_20261120').resolve())
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
    return h.hexdigest()
assert ROOT.name=='SSCity_01a1f316_20261120' and ROOT.parent==Path('E:/CompetitorRender')
assert OUT.drive.upper()=='D:' and not (OUT/'执行回执.json').exists()
approved={str(row['id']):row for row in read(A/'leader已批_汇总/manifest.json')['records']};online=set();proofs=[]
for p in (R/'美术资产').glob('SS*线上交付*.json'):
    resolved=resolve_receipt(p)
    if resolved is None:continue
    j,policy,bindings,proof=resolved
    online|={k.rsplit('-',1)[1] for k in bindings};proofs.append(proof)
records=[];skipped=[];metadata_bytes=0;hashcache={}
for p in ROOT.rglob('native_frames.zip'):
    relative=p.resolve().relative_to(ROOT);parts=relative.parts
    if len(parts)!=5 or parts[0] not in ['导出作业','恢复作业'] or parts[2]!='out' or parts[3] not in approved.keys()&online or (requested is not None and parts[3] not in requested):
        skipped.append({'path':str(p),'reason':'unapproved/unpublished or outside recognized own raw-frame job layout; retain'});continue
    assert p.is_file() and not p.is_symlink();sid=parts[3];row=approved[sid]
    if not isinstance(row.get('original_frames'),dict) or str(p).lower()!=row['original_frames']['path'].lower():
        skipped.append({'path':str(p),'reason':'Not the exact archive bound to the approved version; retain'});continue
    assert all(Path(row[k]['path']).is_file() and Path(row[k]['path']).stat().st_size==row[k]['bytes'] for k in ['cover','detail','mp4'])
    with zipfile.ZipFile(p) as z:
        info=[i for i in z.infolist() if not i.is_dir()];metadata=[];image_count=0;unsafe=False
        for item in info:
            name=PurePosixPath(item.filename.replace('\\','/'))
            assert not name.is_absolute() and '..' not in name.parts
            if name.suffix.lower() in ['.png','.jpg','.jpeg'] and name.name.startswith('frame_'):image_count+=1
            elif name.suffix.lower() in ['.json','.jsonl','.txt','.csv','.log']:metadata.append(item.filename);metadata_bytes+=item.file_size
            else:unsafe=True
        if unsafe or not image_count:
            skipped.append({'path':str(p),'reason':'Archive contains non-frame/source/media data or no raw frames; retain'});continue
    st=p.stat();inode=(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)
    if inode not in hashcache:hashcache[inode]=sha(p)
    assert hashcache[inode]==row['original_frames']['sha256'],('Archive differs from the approved version',sid,p)
    records.append({'path':str(p),'relative_path':str(relative),'id':sid,'bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'hardlink_count_before':st.st_nlink,'sha256':hashcache[inode],'raw_frame_entries':image_count,'metadata_entries':metadata,'metadata_preserved':[]})
assert records and shutil.disk_usage('D:/').free-metadata_bytes-32*2**20>=5*2**30
# Preserve every JSON/probe/clock record inside the archives on D before deleting ZIPs.
for row in records:
    p=Path(row['path']);relative=Path(row['relative_path']);destroot=OUT/'保留帧JSON'/relative.parent
    with zipfile.ZipFile(p) as z:
        for name in row['metadata_entries']:
            pure=PurePosixPath(name.replace('\\','/'));dest=destroot.joinpath(*pure.parts);assert dest.resolve().is_relative_to(OUT.resolve())
            data=z.read(name);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
            row['metadata_preserved'].append({'entry':name,'path':str(dest),'bytes':len(data),'sha256':sha(dest)})
targets={Path(row['path']).resolve() for row in records};assert len(targets)==len(records)
before={str(p):{'bytes':p.stat().st_size,'mtime_ns':p.stat().st_mtime_ns} for p in ROOT.rglob('*') if p.is_file() and p.resolve() not in targets}
receipt={'started_at':datetime.now().astimezone().isoformat(),'authority':'User-forwarded leader2026-11-20 15:38 explicitly permits own approved+online raw frames/ZIP; supersedes old keep-frame-ZIP restriction for these exact IDs','root':str(ROOT),'approval_proofs':proofs,'records':records,'skipped_retained':skipped,'kept_other_files':len(before),'preserved_zip_metadata_bytes':metadata_bytes,'free_GiB_before':{d:shutil.disk_usage(d+':/').free/2**30 for d in 'CDE'},'deleted':[],'deleted_bytes':0,'state':'preflight and embedded JSON preservation passed'}
write(OUT/'执行回执.json',receipt)
for row in records:
    p=Path(row['path']);assert p.resolve().is_relative_to(ROOT) and p.name=='native_frames.zip' and p.stat().st_size==row['bytes'] and p.stat().st_mtime_ns==row['mtime_ns']
    p.unlink();receipt['deleted'].append(row['path']);receipt['deleted_bytes']+=row['bytes']
changed=[name for name,meta in before.items() if not Path(name).is_file() or Path(name).stat().st_size!=meta['bytes'] or Path(name).stat().st_mtime_ns!=meta['mtime_ns']]
receipt.update(finished_at=datetime.now().astimezone().isoformat(),deleted_archive_count=len(receipt['deleted']),affected_ids=sorted({x['id'] for x in records}),deleted_logical_GiB=receipt['deleted_bytes']/2**30,free_GiB_after={d:shutil.disk_usage(d+':/').free/2**30 for d in 'CDE'},protected_file_metadata_changes=changed,all_targets_absent=all(not p.exists() for p in targets),all_embedded_metadata_preserved=all(Path(info['path']).is_file() and sha(Path(info['path']))==info['sha256'] for row in records for info in row['metadata_preserved']),state='completed' if not changed else 'completed; external changes need inspection')
receipt['E_net_free_change_GiB']=receipt['free_GiB_after']['E']-receipt['free_GiB_before']['E'];write(OUT/'执行回执.json',receipt)
assert not changed and receipt['all_embedded_metadata_preserved']
print(json.dumps({k:receipt[k] for k in ['state','deleted_archive_count','deleted_logical_GiB','E_net_free_change_GiB','free_GiB_after','kept_other_files','preserved_zip_metadata_bytes','protected_file_metadata_changes']},ensure_ascii=False))
