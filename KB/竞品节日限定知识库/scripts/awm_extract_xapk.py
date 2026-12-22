"""Extract an original gamelab XAPK without resigning; retain archive and source receipt.

Reuses the exercised LastWar extraction recipe. Only manifest-declared APKs, no paths.
Requires a fresh output directory and 512 MiB reserve after extraction.
"""
import argparse,hashlib,json,shutil,zipfile
from pathlib import Path

ap=argparse.ArgumentParser(__doc__)
ap.add_argument('--xapk',type=Path,required=True)
ap.add_argument('--out',type=Path,required=True)
ap.add_argument('--minimum-free-gib',type=float,default=.5)
args=ap.parse_args()
cache=Path('D:/gamelab_cache').resolve()
assert args.xapk.resolve().is_relative_to(cache) and args.out.resolve().is_relative_to(cache)
assert not args.out.exists(),'Fresh output directory required'
r=json.loads(args.xapk.with_name(args.xapk.name+'.receipt.json').read_text(encoding='utf-8'))
assert (r['http']==200 or (r['http']==206 and r.get('resumed_transfer'))) and r['exit']==0 and not r['head']
assert int(r['bytes_downloaded'])==args.xapk.stat().st_size
with zipfile.ZipFile(args.xapk) as z:
    m=json.loads(z.read('manifest.json'))
    rows=m['split_apks'];assert isinstance(rows,list) and rows
    names=[row['file'] for row in rows]
    assert len(set(names))==len(names)
    assert all(Path(n).name==n and n.endswith('.apk') for n in names)
    members=[z.getinfo(n) for n in names]
    total=sum(x.file_size for x in members)
    assert .5<=args.minimum_free_gib<=20
    reserve=int(args.minimum_free_gib*2**30)
    assert shutil.disk_usage(cache).free>total+reserve,'Insufficient D reserve; no extraction started'
    args.out.mkdir(parents=True)
    records=[]
    for info in members:
        p=args.out/info.filename
        with z.open(info) as src,p.open('xb') as dst:
            while True:
                chunk=src.read(1024*1024)
                if not chunk:break
                assert shutil.disk_usage(cache).free>reserve+len(chunk),'D reserve reached; partial retained'
                dst.write(chunk)
        assert p.stat().st_size==info.file_size
        with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
        records.append({'file':p.name,'bytes':p.stat().st_size,'sha256':sha,'zip_crc32':f'{info.CRC:08x}'})
(args.out/'apk-inputs.sha256').write_bytes(''.join(x['sha256']+'  '+x['file']+'\n' for x in records).encode('ascii'))
proof={'package':m['package_name'],'version':m['version_name'],'versionCode':m['version_code'],
       'archive':str(args.xapk),'gamelab_url':r.get('project_or_file'),'source_url':r.get('project_or_file') or r.get('observed_download_endpoint'),'source_provider':r.get('source_provider','gamelab'),'files':records,'bytes':total,
       'verification':'Original archive retained; HTTP size, ZIP extraction CRC and local fingerprints checked. Manifest-declared versions still require APK AXML inspection; independent signing authenticity not certified.'}
(args.out.parent/'xapk_manifest.json').write_bytes((json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
(args.out.parent/'apk-set-evidence.json').write_bytes((json.dumps(proof,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
print(json.dumps({k:proof[k] for k in ['package','version','versionCode','bytes','files']},ensure_ascii=False))
