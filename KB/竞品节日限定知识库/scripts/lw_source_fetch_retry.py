"""Stage exact failed DLC files for a no-device AWM fetch; import only CRC/SHA-verified bytes."""
import argparse,hashlib,json,shutil,zlib
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--ids',nargs='+',required=True);ap.add_argument('--revision',required=True);ap.add_argument('--import-dir',type=Path);ap.add_argument('--job');ap.add_argument('--allow-empty',action='store_true');args=ap.parse_args()
ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
assert args.revision.replace('-','').isalnum()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
owned={r['id'] for r in read(ROOT/'美术资产/交付暂存/A主城_20261119/LW_前半_范围与进度.json')['records']};assert set(args.ids)<=owned
mapping=read(BASE/'city_root_dlc_map.json');index=mapping['bundle_index'];todo=[b['id'] for r in mapping['records'] if r['id'] in args.ids for b in r['bundles']];selected={}
while todo:
    bid=todo.pop()
    if bid in selected:continue
    b=index[str(bid)];selected[bid]=b;todo.extend(b['dependencies'])
out=Path(r'D:\gamelab_cache\_awm\20261120')/('lw_source_'+args.revision)
if not args.import_dir:
    assert not out.exists();assert shutil.disk_usage(BASE).free>=5*1024**3
    pending=[]
    for b in selected.values():
        p=BASE/'original_cdn'/b['name'];r=p.with_suffix('.bundle.receipt.json')
        if r.exists() and read(r).get('accepted') and p.exists() and p.stat().st_size==b['size']:continue
        pending.append(b)
    if not pending:
        assert args.allow_empty
        print(json.dumps({'files':0,'source_receipts_already_present':True,'input_created':False},ensure_ascii=False));raise SystemExit
    out.mkdir(parents=True)
    (out/'pending_downloads.json').write_text(json.dumps(pending,ensure_ascii=False,indent=2),encoding='utf-8')
    shutil.copyfile(ROOT/'scripts/lw_city_half_01a1f316/source_fetch.py',out/'source_fetch.py')
    print(json.dumps({'input':str(out),'files':len(pending),'expected_bytes':sum(b['size'] for b in pending)},ensure_ascii=False))
else:
    assert args.job
    pending=read(out/'pending_downloads.json');receipts=[]
    for b in pending:
        source=args.import_dir/'out'/b['name'];r=read(source.with_name(source.name+'.receipt.json'));raw=source.read_bytes()
        assert r['accepted'] and len(raw)==b['size'] and zlib.crc32(raw)==b['crc'] and raw.startswith(b'UnityFS') and sha(source)==r['sha256']
        target=BASE/'original_cdn'/b['name'];assert target.resolve().parent==(BASE/'original_cdn').resolve()
        receipt=target.with_suffix('.bundle.receipt.json');stamp=datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        if target.exists() and target.read_bytes()==raw:continue
        if receipt.exists():
            old=read(receipt);assert old['accepted'] is False and Path(old['path']).resolve()==target.resolve()
            shutil.copyfile(receipt,receipt.with_name(receipt.name+'.failed-'+stamp+'.json'))
        if target.exists():target.rename(target.with_name(target.name+'.failed-'+stamp+'.partial'))
        shutil.copyfile(source,target);assert sha(target)==r['sha256']
        value={'at':datetime.now().astimezone().isoformat(),'url':r['url'],'path':str(target),'http':200,'exit':0,'expected_bytes':b['size'],'actual_bytes':len(raw),'manifest_crc':b['crc'],'file_crc32':zlib.crc32(raw),'sha256':sha(target),'accepted':True,'awm_source_job':args.job,'awm_source_receipt':str(source.with_name(source.name+'.receipt.json'))}
        receipt.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8');receipts.append(value)
    (out/'import_receipt.json').write_text(json.dumps({'job':args.job,'records':receipts},ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'imported':len(receipts),'job':args.job},ensure_ascii=False))
