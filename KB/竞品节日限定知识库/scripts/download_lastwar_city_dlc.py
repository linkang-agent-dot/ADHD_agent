"""Fetch only exact city-root bundles named by the original official update index."""
import argparse,hashlib,json,shutil,subprocess,time,zlib
from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
ap=argparse.ArgumentParser();ap.add_argument('--limit',type=int,default=10);ap.add_argument('--offset',type=int,default=0);ap.add_argument('--skin-ids',nargs='+');ap.add_argument('--dependencies',action='store_true');ap.add_argument('--retry-failed',action='store_true');a=ap.parse_args()
d=json.loads((BASE/'city_root_dlc_map.json').read_text(encoding='utf-8'));rows=d['records'][a.offset:a.offset+a.limit]
selected={b['name']:b for r in rows for b in r['bundles']}
if a.skin_ids:
    rows=[r for r in d['records'] if r['id'] in a.skin_ids]
    selected={b['name']:b for r in rows for b in r['bundles']}
if a.dependencies:
    assert a.skin_ids,'Dependencies require an explicit small skin list'
    visited=set();todo=[b['id'] for b in selected.values()]
    while todo:
        bid=todo.pop()
        if bid in visited:continue
        visited.add(bid);b=d['bundle_index'][str(bid)];selected[b['name']]=b;todo.extend(b['dependencies'])
assert shutil.disk_usage(BASE).free>=5*2**30,'D below 5GiB; run authorized cleanup before continuing'
out=BASE/'original_cdn';out.mkdir(exist_ok=True)
start=time.monotonic()
def fetch(b):
    target=out/b['name'];receipt=target.with_suffix('.bundle.receipt.json')
    if receipt.exists():
        old=json.loads(receipt.read_text(encoding='utf-8'))
        if old.get('accepted') and target.exists() and target.stat().st_size==b['size']:return old
        if a.retry_failed:
            assert old.get('accepted') is False and Path(old['path']).resolve()==target.resolve()
            assert target.resolve().parent==out.resolve()
            suffix='.failed-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')
            shutil.copyfile(receipt,receipt.with_name(receipt.name+suffix+'.json'))
            if target.exists():target.rename(target.with_name(target.name+suffix+'.partial'))
    assert not target.exists(),'Do not overwrite failed download; inspect and use a new evidence directory'
    url='https://lastwar-cdn.akamaized.net/hotupdate/com.fun.lastwar.gp/Android/'+b['name']
    run=subprocess.run(['curl.exe','-sS','--fail-with-body','--location','--connect-timeout','15','--max-time','50','--max-filesize',str(b['size']+1024),'-o',str(target),'-w','%{json}',url],capture_output=True,encoding='utf-8',errors='replace')
    try:meta=json.loads(run.stdout)
    except ValueError:meta={}
    raw=target.read_bytes() if target.exists() else b''
    r={'at':datetime.now().astimezone().isoformat(),'url':url,'path':str(target),'http':meta.get('http_code'),'exit':run.returncode,'seconds':meta.get('time_total'),
       'expected_bytes':b['size'],'actual_bytes':len(raw),'manifest_crc':b['crc'],'file_crc32':zlib.crc32(raw),'sha256':hashlib.sha256(raw).hexdigest(),'magic_hex':raw[:32].hex(),'error':run.stderr[:300]}
    r['accepted']=run.returncode==0 and r['http']==200 and len(raw)==b['size'] and zlib.crc32(raw)==b['crc'] and raw.startswith(b'UnityFS')
    receipt.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
    return r
with ThreadPoolExecutor(max_workers=4) as pool:receipts=list(pool.map(fetch,selected.values()))
report={'at':datetime.now().astimezone().isoformat(),'source_manifest_sha256':d['manifest_sha256'],'offset':a.offset,'count':len(rows),'seconds':time.monotonic()-start,
        'ids':[r['id'] for r in rows],'receipts':receipts,'accepted':sum(r['accepted'] for r in receipts),'scope':'exact configured city roots and their indexed transitive dependencies; no APK download/install' if a.dependencies else 'exact configured city roots only; no APK download/install; dependencies not yet fetched'}
label=('_'.join(a.skin_ids)+'_dependencies' if a.skin_ids else f'{a.offset}_{a.limit}')
(BASE/f'root_download_{label}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'roots':len(rows),'distinct_bundles':len(selected),'accepted':report['accepted'],'seconds':report['seconds'],'bytes':sum(r['actual_bytes'] for r in receipts),'failures':[r for r in receipts if not r['accepted']]},ensure_ascii=False))
