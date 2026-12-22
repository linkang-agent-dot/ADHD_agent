"""Extract bounded original Unity startup files for static UI inspection, no Unity run.

Reuses LastWar/LastAsylum's verified split-file reassembly. Does not execute code.
"""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
ap=argparse.ArgumentParser(__doc__)
ap.add_argument('--apk',type=Path,required=True)
ap.add_argument('--out',type=Path,required=True)
args=ap.parse_args()
assert args.apk.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
roots=[Path('D:/gamelab_cache').resolve(),Path('C:/ADHD_agent/KB/竞品节日限定知识库/真机验证').resolve()]
assert any(args.out.resolve().is_relative_to(r) for r in roots) and not args.out.exists()
prefix='assets/bin/Data/'
with zipfile.ZipFile(args.apk) as z:
    names=set(z.namelist());groups={}
    for base in ['level0','sharedassets0.assets','globalgamemanagers','globalgamemanagers.assets']:
        if prefix+base in names:groups[base]=[prefix+base]
        else:
            parts=[n for n in names if re.fullmatch(re.escape(prefix+base)+r'\.split\d+',n)]
            if parts:
                parts.sort(key=lambda n:int(n.rsplit('split',1)[1]))
                assert [int(n.rsplit('split',1)[1]) for n in parts]==list(range(len(parts)))
                groups[base]=parts
    assert 'level0' in groups and 'globalgamemanagers.assets' in groups
    total=sum(z.getinfo(n).file_size for ns in groups.values() for n in ns)
    assert total<=16*1024**2,'Refine startup extraction; do not unpack the whole APK'
    args.out.mkdir(parents=True)
    records=[]
    for base,members in groups.items():
        p=args.out/base
        with p.open('xb') as dst:
            for name in members:dst.write(z.read(name))  # ZIP CRC checked on each bounded member.
        with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
        records.append({'output':str(p),'bytes':p.stat().st_size,'sha256':sha,
            'members':[{'name':n,'bytes':z.getinfo(n).file_size,'crc32':f'{z.getinfo(n).CRC:08x}'} for n in members]})
manifest={'apk':str(args.apk),'files':records,'scope':'Original ZIP members, CRC and disk hashes; no runtime or custom-type-field claims.'}
(args.out/'extraction.json').write_bytes((json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
print(json.dumps({'files':len(records),'bytes':total,'out':str(args.out)},ensure_ascii=False))
