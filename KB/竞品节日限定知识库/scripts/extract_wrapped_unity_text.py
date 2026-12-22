"""Extract selected TextAssets from a bundle, retaining the original and provenance.

DarkWar uses an eight-byte UnityRaw prefix before a normal UnityFS header.
This removes only that verified prefix in memory; it does not decrypt payloads.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(__doc__)
    ap.add_argument('source',type=Path);ap.add_argument('--out-dir',type=Path,required=True)
    ap.add_argument('--match',required=True);ap.add_argument('--python-libs',type=Path,required=True)
    args=ap.parse_args()
    assert args.out_dir.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
    sys.path.insert(0,str(args.python_libs));import UnityPy
    raw=args.source.read_bytes();skip=8 if raw.startswith(b'UnityRawUnityFS\0') else 0
    assert raw[skip:].startswith(b'UnityFS\0')
    # Stored UnityFS total length excludes the wrapper. UnityPy checks the rest.
    env=UnityPy.load(raw[skip:]);assets=[]
    args.out_dir.mkdir(parents=True,exist_ok=True)
    for o in env.objects:
        if o.type.name!='TextAsset':continue
        a=o.read();row={'name':a.m_Name,'path_id':o.path_id}
        if re.search(args.match,a.m_Name,re.I):
            assert Path(a.m_Name).name==a.m_Name and '/' not in a.m_Name and '\\' not in a.m_Name
            payload=a.m_Script.encode('utf-8','surrogateescape') if isinstance(a.m_Script,str) else a.m_Script
            target=args.out_dir/(a.m_Name+'.bytes')
            if target.exists():assert target.read_bytes()==payload
            else:target.write_bytes(payload)
            row.update(output=str(target),bytes=len(payload),sha256=hashlib.sha256(payload).hexdigest(),header=payload[:8].hex())
        assets.append(row)
    result={'source':str(args.source),'sha256':hashlib.sha256(raw).hexdigest(),
        'wrapper_removed_bytes':skip,'objects':len(env.objects),'text_assets':assets}
    (args.out_dir/'textasset_index.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'source':str(args.source),'objects':len(env.objects),'text_assets':len(assets),
        'selected':[r for r in assets if 'output' in r]},ensure_ascii=False))

if __name__=='__main__':main()
