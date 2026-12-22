"""Bind downloaded APKs to their inspected manifests and receipts, then emit LF hashes."""
import argparse,hashlib,json
from pathlib import Path
ap=argparse.ArgumentParser(__doc__)
ap.add_argument('--apk-dir',type=Path,required=True)
ap.add_argument('--inspection',type=Path,action='append',required=True)
ap.add_argument('--out',type=Path,required=True)
args=ap.parse_args()
assert args.apk_dir.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
rows=[json.loads(p.read_text(encoding='utf-8')) for p in args.inspection]
assert {Path(r['apk']).resolve() for r in rows}=={p.resolve() for p in args.apk_dir.glob('*.apk')}
packages={r['manifest']['package'] for r in rows};versions={r['manifest']['versionCode'] for r in rows}
assert len(packages)==len(versions)==1
checked=[]
for row in rows:
    p=Path(row['apk']);assert p.stat().st_size==row['bytes']
    receipt=json.loads(p.with_name(p.name+'.receipt.json').read_text(encoding='utf-8'))
    assert receipt['http']==200 and receipt['exit']==0 and not receipt['head'] and int(receipt['bytes_downloaded'])==p.stat().st_size
    with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    checked.append({'file':p.name,'bytes':p.stat().st_size,'sha256':sha,'gamelab_url':receipt['project_or_file']})
(args.apk_dir/'apk-inputs.sha256').write_bytes(''.join(x['sha256']+'  '+x['file']+'\n' for x in checked).encode('ascii'))
assert not args.out.exists()
proof={'package':next(iter(packages)),'versionCode':next(iter(versions)),'versionNames':[r['manifest'].get('versionName') for r in rows if r['manifest'].get('versionName')],'files':checked,'bytes':sum(x['bytes'] for x in checked),'scope':'HTTP receipt sizes, ZIP manifest CRC, same package/version and local fingerprints; not live server/config proof or independent signing-origin verification.'}
args.out.write_bytes((json.dumps(proof,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
print(json.dumps({k:proof[k] for k in ['package','versionCode','versionNames','bytes']},ensure_ascii=False))
