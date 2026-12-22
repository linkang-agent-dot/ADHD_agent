"""Extract bounded selected text members, without executing them or unpacking all media."""
import argparse
import hashlib
import json
import re
import tarfile
from pathlib import Path

ap=argparse.ArgumentParser(__doc__);ap.add_argument('archive',type=Path)
ap.add_argument('--match',required=True);ap.add_argument('--out-dir',type=Path,required=True)
args=ap.parse_args();assert args.out_dir.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
out=[];args.out_dir.mkdir(parents=True,exist_ok=True)
with tarfile.open(args.archive) as t:
    members=[m for m in t.getmembers() if m.isfile() and '/._' not in m.name and re.search(args.match,m.name)]
    assert sum(m.size for m in members)<=20*1024*1024,'Refine text selection'
    for m in members:
        assert Path(m.name).suffix in ['.lua','.txt','.md','.json','.csv']
        target=(args.out_dir/m.name).resolve()
        assert target.is_relative_to(args.out_dir.resolve())
        target.parent.mkdir(parents=True,exist_ok=True)
        payload=t.extractfile(m).read();assert len(payload)==m.size
        if target.exists():assert target.read_bytes()==payload
        else:target.write_bytes(payload)
        out.append({'member':m.name,'file':str(target),'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest()})
result={'archive':str(args.archive),'sources':out}
(args.out_dir/'tar_member_manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'members':len(out),'bytes':sum(r['bytes'] for r in out),'names':[Path(r['file']).name for r in out][:18]}))
