"""Read a ZIP/APK stored inside a gamelab ZIP/XAPK without downloading its whole parent.

Requires ZIP_STORED on the outer member for ZipExtFile's direct-seek fast path.
Saved range fragments are partial evidence; extracted inner members get CRC checked.
"""
import argparse
import json
import re
import zipfile
from pathlib import Path
from remote_zip import RemoteZipFile,on_cache

def main():
    ap=argparse.ArgumentParser(__doc__)
    ap.add_argument('--url',required=True)
    ap.add_argument('--headers',type=Path,required=True)
    ap.add_argument('--member',required=True)
    ap.add_argument('--out-dir',type=Path,required=True)
    ap.add_argument('--match',default='')
    ap.add_argument('--extract')
    ap.add_argument('--destination',type=Path)
    args=ap.parse_args()
    size=re.search(r'(?im)^Content-Length:\s*(\d+)',args.headers.read_text(encoding='utf-8'))
    assert size,'Missing HEAD Content-Length'
    out=on_cache(args.out_dir)
    remote=RemoteZipFile(args.url,int(size[1]),out/'ranges')
    with zipfile.ZipFile(remote) as outer:
        info=outer.getinfo(args.member)
        assert info.compress_type==zipfile.ZIP_STORED and not info.flag_bits&1,'Outer member must support direct seek'
        with outer.open(info) as stream,zipfile.ZipFile(stream) as inner:
            entries=[{'name':r.filename,'bytes':r.file_size,'compressed':r.compress_size,
                'compression':r.compress_type,'crc32':r.CRC} for r in inner.infolist()]
            index={'url':remote.url,'outer_member':args.member,'outer_member_bytes':info.file_size,
                'entries':entries,'limitation':'partial outer archive, no full parent CRC/SHA; selected inner CRC checked on read'}
            (out/(Path(args.member).stem+'_index.json')).write_text(json.dumps(index,ensure_ascii=False,indent=2),encoding='utf-8')
            if args.extract:
                assert args.destination
                target=on_cache(args.destination); assert not target.exists()
                target.parent.mkdir(exist_ok=True,parents=True)
                target.write_bytes(inner.read(args.extract))
                origin={'url':remote.url,'outer_member':args.member,'inner_member':args.extract,
                    'crc32':inner.getinfo(args.extract).CRC,'bytes':target.stat().st_size}
                target.with_name(target.name+'.origin.json').write_text(json.dumps(origin,ensure_ascii=False,indent=2),encoding='utf-8')
                print(json.dumps({'output':str(target),**origin},ensure_ascii=False))
            matches=[r for r in entries if not args.match or re.search(args.match,r['name'],re.I)]
            print(json.dumps({'entries':len(entries),'matched':len(matches),'sample':matches[:18],
                'cached_range_bytes':sum(p.stat().st_size for p in (out/'ranges').glob('*.bin'))},ensure_ascii=False))

if __name__=='__main__':main()
